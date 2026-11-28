"""Reproducible Module 4 model run; predictors are available at checkout."""
from __future__ import annotations
import json, warnings
from pathlib import Path
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix,
    f1_score, fbeta_score, precision_score, precision_recall_curve, recall_score,
    roc_auc_score, RocCurveDisplay)
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT=Path(__file__).resolve().parents[1]; HERE=Path(__file__).resolve().parent
RAW=ROOT/"data"/"raw"; OUT=HERE/"reports"; ART=HERE/"model_artifacts"; PLOTS=OUT/"figures"
for p in (OUT,ART,PLOTS): p.mkdir(parents=True,exist_ok=True)
NUM=["estimated_lead_days","item_count","basket_value","freight_value"]
CAT=["category","customer_region","seller_region","purchase_month","purchase_weekday","purchase_hour"]
FEATURES=NUM+CAT
GROUP_LABELS={"estimated_lead_days":"Planned delivery promise (days)","item_count":"Number of items",
 "basket_value":"Basket value","freight_value":"Freight amount","category":"Main product category",
 "customer_region":"Customer macroregion","seller_region":"Seller macroregion",
 "purchase_month":"Purchase month","purchase_weekday":"Purchase weekday","purchase_hour":"Purchase hour"}
REGIONS={"North":"AC AM AP PA RO RR TO","Northeast":"AL BA CE MA PB PE PI RN SE","Central-West":"DF GO MT MS","Southeast":"ES MG RJ SP","South":"PR RS SC"}

def region(state): return next((r for r,states in REGIONS.items() if state in states.split()),"Unknown")

def load_model_table():
    files={"orders":("olist_orders_dataset.csv",["order_id","customer_id","order_status","order_purchase_timestamp","order_delivered_customer_date","order_estimated_delivery_date"]),
      "customers":("olist_customers_dataset.csv",["customer_id","customer_state"]),"items":("olist_order_items_dataset.csv",["order_id","product_id","seller_id","price","freight_value"]),
      "products":("olist_products_dataset.csv",["product_id","product_category_name"]),"sellers":("olist_sellers_dataset.csv",["seller_id","seller_state"]),
      "translation":("product_category_name_translation.csv",["product_category_name","product_category_name_english"])}
    t={k:pd.read_csv(RAW/f, usecols=c) for k,(f,c) in files.items()}
    o=t["orders"].drop_duplicates("order_id").copy()
    for c in ["order_purchase_timestamp","order_delivered_customer_date","order_estimated_delivery_date"]: o[c]=pd.to_datetime(o[c],errors="coerce",utc=True)
    o=o.merge(t["customers"].drop_duplicates("customer_id"),on="customer_id",how="left",validate="many_to_one")
    it=t["items"].drop_duplicates().merge(t["products"].drop_duplicates("product_id"),on="product_id",how="left",validate="many_to_one")
    it=it.merge(t["translation"].drop_duplicates("product_category_name"),on="product_category_name",how="left",validate="many_to_one")
    it=it.merge(t["sellers"].drop_duplicates("seller_id"),on="seller_id",how="left",validate="many_to_one")
    it["category"]=it.product_category_name_english.fillna("Unknown")
    item=it.groupby("order_id",as_index=False).agg(item_count=("product_id","size"),basket_value=("price","sum"),freight_value=("freight_value","sum"),
      category=("category",lambda s:s.mode().iat[0] if not s.mode().empty else "Unknown"),seller_state=("seller_state",lambda s:s.dropna().mode().iat[0] if not s.dropna().empty else "Unknown"))
    o=o.merge(item,on="order_id",how="inner",validate="one_to_one")
    eligible=o.order_status.eq("delivered")&o.order_purchase_timestamp.notna()&o.order_delivered_customer_date.notna()&o.order_estimated_delivery_date.notna()
    o=o.loc[eligible].copy(); o["late"]=(o.order_delivered_customer_date>o.order_estimated_delivery_date).astype("int8")
    o["estimated_lead_days"]=(o.order_estimated_delivery_date-o.order_purchase_timestamp).dt.total_seconds()/86400
    o["purchase_month"]=o.order_purchase_timestamp.dt.month.astype(str); o["purchase_weekday"]=o.order_purchase_timestamp.dt.dayofweek.astype(str); o["purchase_hour"]=o.order_purchase_timestamp.dt.hour.astype(str)
    o["customer_region"]=o.customer_state.map(region).fillna("Unknown"); o["seller_region"]=o.seller_state.map(region).fillna("Unknown")
    return o[["order_purchase_timestamp","late",*FEATURES]].replace([np.inf,-np.inf],np.nan).dropna(subset=NUM+["late"])

def make_preprocessor():
    return ColumnTransformer([("numeric",Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())]),NUM),
      ("categorical",Pipeline([("impute",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore",min_frequency=25))]),CAT)])

def score(y,pred,prob):
    return {"accuracy":float(accuracy_score(y,pred)),"precision":float(precision_score(y,pred,zero_division=0)),"recall":float(recall_score(y,pred,zero_division=0)),"f1":float(f1_score(y,pred,zero_division=0)),
      "roc_auc":float(roc_auc_score(y,prob)),"pr_auc":float(average_precision_score(y,prob))}

def fairness_table(y,pred,regions):
    rows=[]
    for g in sorted(pd.Series(regions).dropna().unique()):
        m=np.asarray(regions)==g; yy=np.asarray(y)[m]; pp=np.asarray(pred)[m]
        rows.append({"region":g,"n":int(m.sum()),"actual_late_rate":float(yy.mean()),"predicted_positive_rate":float(pp.mean()),"tpr":float(((pp==1)&(yy==1)).sum()/max(1,(yy==1).sum())),"fpr":float(((pp==1)&(yy==0)).sum()/max(1,(yy==0).sum()))})
    df=pd.DataFrame(rows); df["predicted_rate_gap_vs_min"]=df.predicted_positive_rate-df.predicted_positive_rate.min(); df.to_csv(OUT/"fairness_metrics.csv",index=False)
    summary={"regional_demographic_parity_difference":float(df.predicted_positive_rate.max()-df.predicted_positive_rate.min()),"regional_disparate_impact_ratio":float(df.predicted_positive_rate.min()/df.predicted_positive_rate.max()) if df.predicted_positive_rate.max() else None,
      "regional_equalized_odds_gap":float(max(df.tpr.max()-df.tpr.min(),df.fpr.max()-df.fpr.min())),"interpretation":"Operational-region diagnostic only; dataset contains no protected demographic attributes."}
    return df,summary

def shap_group(feature_name):
    n=str(feature_name).split("__",1)[-1]
    for f in FEATURES:
        if n==f or n.startswith(f+"_"): return f
    return n

def main():
    import mlflow
    tracking_db=HERE/"mlflow.db"; mlflow.set_tracking_uri(f"sqlite:///{tracking_db.as_posix()}")
    from mlflow.tracking import MlflowClient
    client=MlflowClient(); exp=client.get_experiment_by_name("Olist Delivery Risk — Module 4")
    if exp is None: client.create_experiment("Olist Delivery Risk — Module 4",artifact_location=(HERE/"mlruns"/"olist_delivery_risk").as_uri())
    mlflow.set_experiment("Olist Delivery Risk — Module 4")
    with mlflow.start_run(run_name="Olist chronological validation, recall-oriented threshold") as run:
        data=load_model_table().sort_values("order_purchase_timestamp").reset_index(drop=True)
        if len(data)<5000: raise ValueError(f"Expected at least 5,000 eligible labeled rows; got {len(data)}")
        # Time-ordered 70/10/20 split: validation chooses the operating threshold; final 20% is untouched until evaluation.
        n=len(data); a=int(n*.70); b=int(n*.80); train=data.iloc[:a].copy(); val=data.iloc[a:b].copy(); test=data.iloc[b:].copy()
        Xtr=train[FEATURES]; ytr=train.late; Xv=val[FEATURES]; yv=val.late; Xte=test[FEATURES]; yte=test.late
        lrpipe=Pipeline([("prep",make_preprocessor()),("model",LogisticRegression(max_iter=1200,class_weight="balanced",random_state=42))])
        tscv=TimeSeriesSplit(n_splits=3)
        coarse=GridSearchCV(lrpipe,{"model__C":[.1,1.,10.]},scoring="average_precision",cv=tscv,n_jobs=1,refit=False).fit(Xtr,ytr)
        c0=float(coarse.best_params_["model__C"]); finevals=sorted(set([max(.001,c0/3),c0,c0*3]))
        fine=GridSearchCV(lrpipe,{"model__C":finevals},scoring="average_precision",cv=tscv,n_jobs=1,refit=True).fit(Xtr,ytr)
        best=fine.best_estimator_; valprob=best.predict_proba(Xv)[:,1]
        precision,recall,thresholds=precision_recall_curve(yv,valprob)
        # F2 is predeclared to weight missed late orders more heavily than false alerts; threshold is selected on validation only.
        f2=(5*precision[:-1]*recall[:-1])/(4*precision[:-1]+recall[:-1]+1e-12)
        ix=int(np.argmax(f2)); threshold=float(thresholds[ix]); val_pred=(valprob>=threshold).astype(int)
        testprob=best.predict_proba(Xte)[:,1]; pred=(testprob>=threshold).astype(int); pred50=(testprob>=.5).astype(int)
        rf=Pipeline([("prep",make_preprocessor()),("model",RandomForestClassifier(n_estimators=120,min_samples_leaf=12,max_features="sqrt",class_weight="balanced_subsample",n_jobs=1,random_state=42))]).fit(Xtr,ytr)
        rfprob=rf.predict_proba(Xte)[:,1]; rf_pred=(rfprob>=.5).astype(int)
        baseline=DummyClassifier(strategy="most_frequent").fit(np.zeros((len(ytr),1)),ytr); basepred=baseline.predict(np.zeros((len(yte),1)))
        results={"rows_total":int(n),"train_rows":len(train),"validation_rows":len(val),"test_rows":len(test),"train_period_start":str(train.order_purchase_timestamp.min()),"train_period_end":str(train.order_purchase_timestamp.max()),
          "validation_period_start":str(val.order_purchase_timestamp.min()),"validation_period_end":str(val.order_purchase_timestamp.max()),"test_period_start":str(test.order_purchase_timestamp.min()),"test_period_end":str(test.order_purchase_timestamp.max()),
          "target_late_rate":float(data.late.mean()),"validation_target_late_rate":float(yv.mean()),"test_target_late_rate":float(yte.mean()),"baseline_majority":score(yte,basepred,np.zeros(len(yte))),
          "coarse_C_grid":[.1,1.,10.],"coarse_best_C":c0,"fine_C_grid":finevals,"best_logistic_C":float(fine.best_params_["model__C"]),"cv_folds":3,"cv_type":"expanding chronological TimeSeriesSplit, training partition only",
          "threshold_policy":"Validation-set threshold maximizing F2 (beta=2); test set never used to choose threshold.","threshold":threshold,"validation_threshold_metrics":score(yv,val_pred,valprob),
          "validation_f2":float(fbeta_score(yv,val_pred,beta=2,zero_division=0)),"models":{"Majority baseline":score(yte,basepred,np.zeros(len(yte))),"Logistic Regression at 0.50":score(yte,pred50,testprob),"Logistic Regression at validation threshold":score(yte,pred,testprob),"Random Forest at 0.50":score(yte,rf_pred,rfprob)},
          "selected_model":"Logistic Regression","selection_rule":"Logistic Regression selected by average precision in coarse-to-fine, 3-fold expanding time-series CV on earliest 70%; threshold selected by validation F2 on next 10%; final 20% reserved for evaluation.",
          "confusion_matrix":confusion_matrix(yte,pred).tolist(),"confusion_matrix_at_050":confusion_matrix(yte,pred50).tolist(),"fairness_threshold":threshold}
        fair,fs=fairness_table(yte,pred,test.customer_region.to_numpy()); results["fairness_summary"]=fs; results["fairness_groups"]=fair.to_dict(orient="records")
        # Risk-oriented visuals and explanatory captions are data-driven and use final hold-out once.
        fig,ax=plt.subplots(figsize=(6,5)); RocCurveDisplay.from_predictions(yte,testprob,ax=ax); ax.set_title("Logistic Regression — Later-period hold-out"); fig.tight_layout(); fig.savefig(PLOTS/"roc_curve.png",dpi=170); plt.close(fig)
        pcurve,rcurve,_=precision_recall_curve(yte,testprob); fig,ax=plt.subplots(figsize=(6,5)); ax.plot(rcurve,pcurve,label=f"Average precision = {average_precision_score(yte,testprob):.3f}"); ax.axhline(yte.mean(),ls="--",color="gray",label=f"Prevalence = {yte.mean():.3f}"); ax.set(xlabel="Recall (late orders found)",ylabel="Precision (alerts correct)",title="Precision–recall trade-off"); ax.legend(); fig.tight_layout(); fig.savefig(PLOTS/"precision_recall_curve.png",dpi=170); plt.close(fig)
        cm=np.asarray(results["confusion_matrix"]); fig,ax=plt.subplots(figsize=(5,4)); ax.imshow(cm,cmap="Blues"); ax.set(xticks=[0,1],yticks=[0,1],xticklabels=["On time","Late"],yticklabels=["On time","Late"],xlabel="Predicted",ylabel="Actual",title=f"Confusion matrix — threshold {threshold:.3f}")
        for (i,j),v in np.ndenumerate(cm): ax.text(j,i,str(v),ha="center",va="center")
        fig.tight_layout(); fig.savefig(PLOTS/"confusion_matrix.png",dpi=170); plt.close(fig)
        joblib.dump(best,ART/"delivery_risk_model.joblib")
        # Aggregate encoded SHAP values back to raw business concepts before plotting.
        Xtrans=best.named_steps["prep"].transform(Xte.iloc[:600]); background=best.named_steps["prep"].transform(Xtr.iloc[:300]); clf=best.named_steps["model"]
        explainer=shap.LinearExplainer(clf,background); sv=explainer(Xtrans); fn=list(best.named_steps["prep"].get_feature_names_out()); groups=np.array([shap_group(x) for x in fn]); vals=np.asarray(sv.values)
        unique=list(dict.fromkeys(groups.tolist())); global_imp={g:float(np.mean(np.sum(np.abs(vals[:,groups==g]),axis=1))) for g in unique}
        pd.DataFrame([{"feature_group":GROUP_LABELS.get(g,g),"mean_abs_log_odds_contribution":v} for g,v in global_imp.items()]).sort_values("mean_abs_log_odds_contribution",ascending=False).to_csv(OUT/"shap_group_importance.csv",index=False)
        ranked=sorted(global_imp,key=global_imp.get); fig,ax=plt.subplots(figsize=(8,5)); ax.barh([GROUP_LABELS.get(g,g) for g in ranked],[global_imp[g] for g in ranked],color="#247A78"); ax.set(xlabel="Mean absolute SHAP contribution (log-odds)",title="Global drivers grouped by business field"); fig.tight_layout(); fig.savefig(PLOTS/"shap_summary.png",dpi=170,bbox_inches="tight"); plt.close(fig)
        localvals=np.asarray(sv.values)[0]; localgroup={g:float(localvals[groups==g].sum()) for g in unique}; base=float(np.asarray(sv.base_values).reshape(-1)[0]); ordered=sorted(unique,key=lambda g:abs(localgroup[g]))
        exp=shap.Explanation(values=np.array([localgroup[g] for g in ordered]),base_values=base,data=np.zeros(len(ordered)),feature_names=[GROUP_LABELS.get(g,g) for g in ordered]); shap.plots.waterfall(exp,max_display=10,show=False); plt.title("One order — grouped business-field contributions"); plt.tight_layout(); plt.savefig(PLOTS/"shap_local.png",dpi=170,bbox_inches="tight"); plt.close()
        # Sensitivity stays descriptive; it is not causal recourse.
        sens=[]; sample=Xte.iloc[:200].copy()
        for delta in [-3,-1,0,1,3]:
            s=sample.copy(); s["estimated_lead_days"]=(s.estimated_lead_days+delta).clip(lower=0); sens.append({"lead_time_shift_days":delta,"mean_predicted_risk":float(best.predict_proba(s)[:,1].mean())})
        pd.DataFrame(sens).to_csv(OUT/"sensitivity_analysis.csv",index=False)
        example=Xte.iloc[[0]].copy(); initial=float(best.predict_proba(example)[0,1]); counter=None
        for d in np.arange(.5,15.1,.5):
            alt=example.copy(); alt["estimated_lead_days"]+=d; p=float(best.predict_proba(alt)[0,1])
            if (initial>=threshold and p<threshold) or (initial<threshold and p>=threshold): counter={"initial_risk":initial,"changed_feature":"estimated_lead_days","scenario_change_days":float(d),"new_risk":p,"threshold":threshold,"caveat":"Model contrast only; checkout promise is not customer recourse and causal effects are untested."}; break
        results["counterfactual_scenario"]=counter or {"initial_risk":initial,"threshold":threshold,"result":"No threshold-crossing scenario found in tested range","caveat":"Perturbation is descriptive, not causal or actionable."}
        results["leakage_controls"]=["All predictors are known at checkout: planned lead time, basket summary, category, broad regions, and purchase calendar.","Actual delivery timestamp is used only to form the retrospective label.","Identifiers, reviews, order status, payment details, and all post-checkout outcomes are excluded.","Preprocessing is fitted inside each CV fold; time-ordered train/validation/test partitions are 70/10/20."]
        results["module_traceability"]={"module1":"Make delivery performance visible; support analyst investigation and customer-service improvement.","module2":"Order-level delivery analytics with privacy, fairness review, human oversight, and no automated adverse action."}
        results["mlflow"]={"tracking_uri":"SQLite backend in module4/mlflow.db; artifacts in module4/mlruns","experiment":"Olist Delivery Risk — Module 4","run_id":run.info.run_id,"registered_model":"OlistDeliveryRisk"}
        (OUT/"metrics.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
        mlflow.log_params({"data_source":"Olist public historical dataset","split":"chronological 70/10/20","threshold_policy":"validation F2 beta=2","selected_threshold":threshold,"coarse_best_C":c0,"fine_best_C":fine.best_params_["model__C"],"cv":"3-fold expanding TimeSeriesSplit","features":",".join(FEATURES),"feature_count":len(FEATURES)})
        mlflow.log_metrics({f"test_{k}":v for k,v in results["models"]["Logistic Regression at validation threshold"].items()}); mlflow.log_metrics({f"validation_{k}":v for k,v in results["validation_threshold_metrics"].items()}); mlflow.log_metric("validation_f2",results["validation_f2"])
        mlflow.log_metrics({f"fairness_{k}":v for k,v in fs.items() if isinstance(v,(int,float)) and v is not None})
        info=mlflow.sklearn.log_model(best,name="model",registered_model_name="OlistDeliveryRisk",skops_trusted_types=["numpy.dtype"]); version=getattr(info,"registered_model_version",None)
        if version is not None:
            try: client.transition_model_version_stage(name="OlistDeliveryRisk",version=str(version),stage="Staging",archive_existing_versions=True); results["mlflow"].update(model_version=version,stage="Staging")
            except Exception as exc: warnings.warn(f"Registered model but could not set Staging: {exc}")
        (OUT/"metrics.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
        for f in [OUT/"metrics.json",OUT/"fairness_metrics.csv",OUT/"shap_group_importance.csv"]: mlflow.log_artifact(str(f))
        mlflow.log_artifacts(str(PLOTS),artifact_path="figures")
        print(json.dumps({"rows":n,"validation_threshold":threshold,"validation_f2":results["validation_f2"],"test_metrics":results["models"]["Logistic Regression at validation threshold"],"mlflow":results["mlflow"]},indent=2))

if __name__=="__main__": main()
