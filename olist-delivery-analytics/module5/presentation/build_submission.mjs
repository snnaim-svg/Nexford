import fs from 'node:fs/promises';
import fsSync from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const ARTIFACT_TOOL='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const { Presentation, PresentationFile } = await import(pathToFileURL(ARTIFACT_TOOL).href);

const ROOT = path.resolve(import.meta.dirname, '../..');
const M4 = path.join(ROOT, 'module4');
const OUT = path.join(import.meta.dirname, 'output');
const BUILD = path.join(import.meta.dirname, '.build');
const SKILL = 'C:/Users/dell/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const M = JSON.parse(await fs.readFile(path.join(M4, 'reports/metrics.json'), 'utf8'));
const C = { navy:'#10283F', teal:'#167F78', mint:'#42CDB8', gold:'#E29A5B', cream:'#F5F3EE', white:'#FFFFFF', ink:'#19364A', muted:'#5B7184', line:'#D6DFE2', pale:'#E8F1EF', red:'#B84D45' };
const W=1280,H=720;
await fs.mkdir(OUT,{recursive:true}); await fs.mkdir(BUILD,{recursive:true});

function box(slide,x,y,w,h,fill,geometry='rect',radius){
  return slide.shapes.add({geometry,position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:'none',width:0},...(radius?{borderRadius:radius}:{})});
}
function txt(slide,text,x,y,w,h,size=22,color=C.ink,bold=false,align='left'){
  const q=slide.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0},text:{text:String(text),style:{fontFamily:'Arial',fontSize:`${size}pt`,color,bold,alignment:align}}});
  q.text.insets=0; return q;
}
function rule(slide,x,y,w,color=C.line,height=2){box(slide,x,y,w,height,color);}
function circle(slide,x,y,d,fill){box(slide,x,y,d,d,fill,'ellipse');}
function addImage(slide,name,x,y,w,h,alt){const blob=new Uint8Array(fsSync.readFileSync(path.join(M4,'reports','figures',name)));slide.images.add({blob,contentType:'image/png',alt,fit:'contain',position:{left:x,top:y,width:w,height:h}});}
function newSlide(p,bg=C.cream){const s=p.slides.add({width:W,height:H});s.background.fill=bg;return s;}
function footer(s,n,source='Source: Module 4 validation; Olist historical data'){
  rule(s,54,674,1172,C.line,1);txt(s,source,58,682,980,20,10,C.muted,false);txt(s,String(n).padStart(2,'0'),1170,680,50,22,11,C.muted,true,'right');
}
function head(s,kicker,title,sub,n,source){
  txt(s,kicker.toUpperCase(),56,30,1000,24,12,C.teal,true);txt(s,title,56,68,1165,58,31,C.navy,true);
  if(sub) txt(s,sub,58,130,1150,36,16,C.muted,false);
  footer(s,n,source);
}
function note(s,text){s.speakerNotes.text=text;}
function pill(s,text,x,y,w,fill=C.pale,color=C.teal){box(s,x,y,w,34,fill,'roundRect',10);txt(s,text,x+10,y+7,w-20,19,12,color,true,'center');}
function lineBetween(s,x1,y1,x2,y2,color=C.teal,thick=4){
  const dx=x2-x1,dy=y2-y1,len=Math.hypot(dx,dy),angle=Math.atan2(dy,dx)*180/Math.PI;
  s.shapes.add({geometry:'rect',position:{left:(x1+x2)/2-len/2,top:(y1+y2)/2-thick/2,width:len,height:thick,rotation:angle},fill:color,line:{style:'solid',fill:'none',width:0}});
}
function metric(s,label,value,x,y,w,color=C.teal,caption=''){
  txt(s,value,x,y,w,60,34,color,true);txt(s,label,x,y+60,w,28,15,C.ink,true);if(caption)txt(s,caption,x,y+89,w,42,12,C.muted,false);
}
function bar(s,x,y,w,h,val,max,color,label,valueText){
  txt(s,label,x,y-26,w,22,13,C.ink,true);box(s,x,y,w,h,C.line,'roundRect',7);box(s,x,y,Math.max(4,w*val/max),h,color,'roundRect',7);txt(s,valueText,x+w+12,y-4,100,25,14,C.navy,true);
}

function buildMain(){
  const p=Presentation.create({slideSize:{width:W,height:H}});
  // 1 Cover
  {
    const s=newSlide(p,C.navy);box(s,878,0,402,H,C.teal);circle(s,942,168,230,C.gold);circle(s,1010,238,96,C.cream);box(s,90,112,10,435,C.mint);
    txt(s,'BAN6800  /  MODULE 5',130,112,650,26,14,C.mint,true);
    txt(s,'Make delivery\nrisk visible',128,182,710,170,48,C.white,true);
    txt(s,'What the model can tell operations\nand where human judgment still matters',132,378,670,92,24,'#D5E4EE');
    txt(s,'Sandra Nassif',132,590,400,30,18,C.white,true);txt(s,'Olist Brazilian e-commerce · Historical order data',132,625,650,22,13,'#BFD0DD');
    note(s,'Purpose: brief non-technical operations and ethics stakeholders on the Module 4 late-delivery model. Sources: Olist dataset (2018), Module 1 Vision Document, Module 2 Project Overview.');
  }
  // 2 Business problem
  {
    const s=newSlide(p);head(s,'Business problem','Late-delivery patterns are hard to see early','Module 1 vision: make delivery performance visible so operations can investigate service issues.',2,'Sources: Module 1 Vision Document; Olist dataset (2018)');
    const labels=[['96,470','eligible delivered orders'],['8.1%','historical late rate'],['2016–2018','source period']];
    labels.forEach((a,i)=>{const x=85+i*385;box(s,x,228,330,154,C.white,'roundRect',15);txt(s,a[0],x+24,252,284,56,35,i===1?C.gold:C.teal,true);txt(s,a[1],x+24,319,284,28,16,C.ink,true);});
    txt(s,'The question for operations',86,438,460,27,16,C.teal,true);txt(s,'Which delivery patterns merit a closer look?',86,478,1000,54,32,C.navy,true);
    txt(s,'The model is an investigation aid. It cannot establish why an order was delayed or prove that a process change will fix it.',88,555,1050,46,18,C.muted);
    note(s,'Historical late-rate is 8.11% in the complete eligible dataset. It is not a current service KPI. State the operational decision need before discussing the model.');
  }
  // 3 Audience and decisions
  {
    const s=newSlide(p);head(s,'Audience','Three groups need different answers','Module 2 stakeholders: operations owns workflow; analytics explains evidence; ethics oversight governs use.',3,'Sources: Module 1 Stakeholder Map; Module 2 Project Overview');
    const cards=[['OPERATIONS LEADS','Where should review capacity go?','See alert volume, late-order recall, and regional service patterns.'],['LOGISTICS ANALYSTS','What should we inspect next?','Compare checkout patterns with operational data.'],['ETHICS / COMPLIANCE','What harms are plausible?','Review privacy, proxy effects, and fairness risks.']];
    cards.forEach((c,i)=>{const x=70+i*400;box(s,x,236,352,260,C.white,'roundRect',14);circle(s,x+26,262,52,[C.teal,C.gold,C.navy][i]);txt(s,String(i+1),x+26,274,52,20,16,C.white,true,'center');txt(s,c[0],x+26,336,300,22,13,C.teal,true);txt(s,c[1],x+26,372,300,55,20,C.navy,true);txt(s,c[2],x+26,440,300,45,14,C.muted);});
    txt(s,'The dashboard supports review and discussion; it does not make the decision.',75,554,1080,36,22,C.navy,true);
    note(s,'Decision rights stay with people. Refer back to the Module 1 stakeholder and oversight structure and Module 2 communication plan.');
  }
  // 4 Plain language model
  {
    const s=newSlide(p);head(s,'Plain-language explanation','A score is a pattern match, not a reason','At checkout, the model compares the order with historical deliveries and estimates late-delivery probability.',4,'Source: Module 4 Model Card; Olist dataset (2018)');
    const steps=[['01','Checkout details','promise · basket · product · broad regions · timing'],['02','Historical patterns','Logistic Regression assigns a probability'],['03','Human review','analyst checks context before any action']];
    steps.forEach((a,i)=>{const x=76+i*405;box(s,x,250,340,168,i===1?C.navy:C.white,'roundRect',15);txt(s,a[0],x+24,270,56,28,16,i===1?C.mint:C.teal,true);txt(s,a[1],x+24,311,290,35,22,i===1?C.white:C.navy,true);txt(s,a[2],x+24,360,292,46,14,i===1?'#D5E4EE':C.muted);if(i<2)lineBetween(s,x+346,332,x+389,332,C.gold,5);});
    box(s,105,475,1070,93,'#FCEFE1','roundRect',13);txt(s,'It does not know the cause of delay, guarantee arrival, or authorize penalties.',134,501,1010,40,21,C.navy,true,'center');
    note(s,'This is the plain-language model explanation. Prediction is retrospective training on delivered orders, intended at checkout. Module 4 excludes identifiers and post-checkout fields.');
  }
  // 5 Model results
  {
    const s=newSlide(p);head(s,'Model results','Ranking is useful; alert quality remains weak','Later-period test: 19,294 orders; 5.3% were late. The chosen model is Logistic Regression.',5,'Source: Module 4 validation report; Olist dataset');
    metric(s,'ROC AUC','0.698',82,228,220,C.teal,'Ranks late orders above on-time orders across thresholds');
    metric(s,'PR AUC','0.090',400,228,220,C.gold,'Test late-order prevalence baseline: 0.053');
    metric(s,'Recall','90.9%',718,228,250,C.teal,'Chosen threshold · 928 of 1,021 late deliveries');
    addImage(s,'roc_curve.png',80,405,520,230,'ROC curve, Module 4 chronological test');
    txt(s,'Interpretation',650,428,480,28,16,C.teal,true);txt(s,'The model contains some ranking signal.\nIts alert precision is only 7.1%, so most flagged orders are not late.',650,470,530,95,22,C.navy,true);
    note(s,'Explain fit-for-purpose metrics: recall matters because missed delays are costly; precision and PR-AUC show whether alerting is workable. ROC-AUC 0.698; average precision 0.090, against 0.053 test prevalence.');
  }
  // 6 Threshold tradeoff
  {
    const s=newSlide(p);head(s,'Decision trade-off','Higher recall creates a heavy review queue','Threshold chosen on a separate validation period using F2; the test set did not select it.',6,'Source: Module 4 metrics.json');
    addImage(s,'precision_recall_curve.png',70,205,720,390,'Precision-recall curve with late-rate baseline');
    box(s,830,231,360,138,C.white,'roundRect',14);txt(s,'At 0.50',858,250,290,28,17,C.navy,true);txt(s,'6.3% recall',858,294,285,35,25,C.teal,true);txt(s,'796 orders flagged',858,335,285,22,15,C.muted);
    box(s,830,397,360,138,'#E5F1EE','roundRect',14);txt(s,`At ${THR()} validation F2`,858,416,290,28,17,C.navy,true);txt(s,'90.9% recall',858,460,285,35,25,C.teal,true);txt(s,'12,981 orders flagged',858,501,285,22,15,C.muted);
    txt(s,'No operational review-capacity limit is documented.',840,558,335,48,15,C.red,true);
    note(s,'F2 weights recall more than precision but is a project rule, not a business-approved threshold. Under chosen F2 threshold, 12,981 orders are flagged; only 7.1% are late. No operational review-capacity limit is documented. At .50 threshold, 796 are flagged and 6.3% of late orders are found.');
  }
  // 7 Confusion matrix
  {
    const s=newSlide(p);head(s,'Visual summary','The confusion matrix shows the cost of recall','At the chosen validation threshold, the model misses 93 late orders and flags 12,053 on-time orders.',7,'Source: Module 4 chronological test confusion matrix');
    addImage(s,'confusion_matrix.png',75,204,620,420,'Confusion matrix at 0.244 threshold');
    metric(s,'Late deliveries found','928',770,248,300,C.teal,'of 1,021 in the hold-out');
    metric(s,'False alerts','12,053',770,407,300,C.gold,'on-time orders flagged for review');
    note(s,'Guide the audience through actual vs predicted cells. Emphasize why accuracy is not the headline metric when positive cases are rare.');
  }
  // 8 SHAP global
  {
    const s=newSlide(p);head(s,'What drives predictions','Time of purchase leads the global SHAP ranking','The global chart groups encoded model inputs into business fields for easier interpretation.',8,'Source: Module 4 SHAP analysis; Lundberg & Lee (2017)');
    addImage(s,'shap_summary.png',65,198,690,428,'Global SHAP importance grouped by source feature');
    box(s,794,232,400,300,C.white,'roundRect',14);txt(s,'Most influential fields',824,256,350,26,17,C.teal,true);txt(s,'1  Purchase month\n2  Promise lead time\n3  Customer macroregion',824,310,340,105,20,C.navy,true);rule(s,824,426,338,C.line);txt(s,'Seasonal and regional patterns merit investigation; they do not establish causes.',824,444,340,66,15,C.muted);
    note(s,'SHAP summarizes contribution magnitudes to the model score. Purchase month is the largest global mean absolute contribution, followed by planned lead time and customer macroregion. This can reflect seasonality and historical logistics conditions; attribution does not establish mechanism or causality.');
  }
  // 9 examples
  {
    const s=newSlide(p);head(s,'Example predictions','Three illustrative orders, three different scores','Profiles are hypothetical feature combinations scored by the Module 4 model—not actual customer records.',9,'Source: Module 4 saved model; scenarios generated for demonstration');
    const rows=[
      {n:'A',title:'Short promise · nearby regions',prob:'75.5%',desc:'Above review threshold. Inspect current service context; the score does not identify the cause.',color:C.gold},
      {n:'B',title:'Longer promise · regions differ',prob:'70.1%',desc:'Also above threshold. Geography and timing may influence the model score.',color:C.gold},
      {n:'C',title:'Short promise · southern regions',prob:'13.3%',desc:'Below threshold. This is not a guarantee that the order will arrive on time.',color:C.teal},
    ];
    rows.forEach((r,i)=>{const x=74+i*400;box(s,x,240,350,285,C.white,'roundRect',14);circle(s,x+25,263,48,r.color);txt(s,r.n,x+25,275,48,20,15,C.white,true,'center');txt(s,r.prob,x+88,259,220,52,33,r.color,true);txt(s,r.title,x+25,333,300,54,19,C.navy,true);txt(s,r.desc,x+25,399,300,93,15,C.muted);});
    txt(s,`Threshold for review: ${THR()}`,77,562,540,30,17,C.teal,true);txt(s,'Probability is not certainty; review input values and context.',650,562,540,30,17,C.navy,true);
    note(s,'Explain that the three examples are designed feature combinations for illustration and do not come from the Olist dataset. Probabilities are actual outputs from the saved Module 4 model.');
  }
  // 10 what-if
  {
    const s=newSlide(p);head(s,'What-if analysis','Longer promise estimates lower average scores here','One checkout field was varied across a fixed sample of 200 test orders; this is model sensitivity, not causal evidence.',10,'Source: Module 4 sensitivity_analysis.csv');
    const vals=[0.2141,0.2019,0.1960,0.1903,0.1792],labs=['−3','−1','0','+1','+3'];
    const xs=[160,365,570,775,980], yBase=520, yTop=258, min=.16,max=.23;
    rule(s,118,yBase,1020,C.line,2);rule(s,118,yTop,1020,C.line,1);
    const ys=vals.map(v=>yBase-(v-min)/(max-min)*(yBase-yTop));
    for(let i=0;i<vals.length-1;i++)lineBetween(s,xs[i],ys[i],xs[i+1],ys[i+1],C.teal,5);
    vals.forEach((v,i)=>{circle(s,xs[i]-8,ys[i]-8,16,C.gold);txt(s,`${(v*100).toFixed(1)}%`,xs[i]-54,ys[i]-43,108,25,16,C.navy,true,'center');txt(s,labs[i],xs[i]-35,538,70,24,15,C.ink,true,'center');});
    txt(s,'Change to promised lead-time input (days)',290,587,680,26,15,C.muted,false,'center');
    box(s,130,625,1000,36,'#FCEFE1','roundRect',8);txt(s,'A what-if edits a model input. It does not change a real order’s delivery outcome.',148,632,964,22,14,C.navy,true,'center');
    note(s,'The average model score declines as estimated lead time increases in this fixed sample. The sample is 200 test cases, with predicted risks only. It does not support causal or actionable recourse: a promise cannot be changed after checkout to guarantee a different outcome.');
  }
  // 11 fairness
  {
    const s=newSlide(p);head(s,'Fairness summary','Regional gaps cannot test protected-group fairness','Olist has no protected demographic attributes. Macroregions are operational service slices only.',11,'Source: Module 4 Fairness Metrics Report; Fairlearn definitions');
    const groups=M.fairness_groups;const max=Math.max(...groups.map(g=>g.predicted_positive_rate));
    groups.forEach((g,i)=>{const y=228+i*73;txt(s,g.region,90,y,200,25,17,C.navy,true);box(s,300,y,610,22,C.line,'roundRect',8);box(s,300,y,610*g.predicted_positive_rate,22,C.teal,'roundRect',8);txt(s,`${(100*g.predicted_positive_rate).toFixed(1)}% flagged  ·  n=${g.n.toLocaleString()}`,930,y-2,290,26,15,C.ink,true);});
    box(s,88,602,1100,48,C.navy,'roundRect',10);txt(s,`Flag-rate spread: ${(100*M.fairness_summary.regional_demographic_parity_difference).toFixed(1)} points  ·  lowest/highest ratio: ${M.fairness_summary.regional_disparate_impact_ratio.toFixed(2)}`,110,613,1055,25,16,C.white,true,'center');
    note(s,'DP difference 0.359 and disparate impact ratio 0.636 are computed across macroregions. Equalized-odds gap is 0.376. These regional diagnostics cannot establish fairness for protected classes. Region can proxy for infrastructure, access, and historical service. Do not use regional threshold mitigation or adverse decisions without governance approval.');
  }
  // 12 limitations
  {
    const s=newSlide(p);head(s,'Limitations & transparency','What the model can—and cannot—support','Continue Module 1’s ethical charter and Module 2’s privacy and governance plan.',12,'Sources: Module 1 Ethical AI Charter; Module 2 Privacy Plan; Module 4 Model Card');
    const left=[['CAN SUPPORT','Prioritize historical patterns for human review.','Compare test results and make alert trade-offs visible.'],['CANNOT SUPPORT','Explain causes or guarantee delivery.','Prove protected-group fairness or justify penalties.']];
    left.forEach((g,i)=>{const x=80+i*570;box(s,x,220,510,340,i===0?'#E6F1EE':'#F9E9E6','roundRect',14);txt(s,g[0],x+30,248,440,28,15,i===0?C.teal:C.red,true);txt(s,g[1],x+30,310,440,78,23,C.navy,true);txt(s,g[2],x+30,415,440,88,17,C.muted);});
    txt(s,'Additional limits: 2016–2018 data · delivered orders only · no carrier, route, weather, or live-capacity fields',85,590,1090,36,16,C.ink,true);
    note(s,'Explicit transparency statement. Keep the project for human review only; no customer impact, seller ranking, sanctions, eligibility, compensation, or automated action. Retention and access controls from Module 2 remain applicable.');
  }
  // 13 implications and next steps
  {
    const s=newSlide(p);head(s,'Business implications','The result is a review question, not a release decision','Evidence supports further operational validation; it does not support a deployment recommendation.',13,'Sources: Module 1 goals and risk register; Module 2 governance; Module 4 validation');
    const stages=[['1','Set review capacity','Operations decides what alert volume analysts can handle.'],['2','Validate on current data','Check matured-order recall, precision, calibration, and seasonal drift.'],['3','Strengthen oversight','Secure lawful subgroup evidence and ethics/compliance review.']];
    stages.forEach((a,i)=>{const x=76+i*405;circle(s,x+20,241,58,[C.teal,C.gold,C.navy][i]);txt(s,a[0],x+20,255,58,26,20,C.white,true,'center');txt(s,a[1],x,330,340,38,22,C.navy,true);txt(s,a[2],x,386,330,93,17,C.muted);if(i<2)lineBetween(s,x+320,270,x+380,270,C.line,6);});
    box(s,95,538,1080,74,C.white,'roundRect',12);txt(s,'Dashboard purpose: make the evidence and its limits visible while stakeholders decide what must be validated next.',122,558,1025,36,20,C.teal,true,'center');
    note(s,'Do not make a formal recommendation. Frame next steps as validation questions for operations, data owners, and the ethics oversight body.');
  }
  // 14 live dashboard and NXU-style references
  {
    const s=newSlide(p,C.navy);txt(s,'Live dashboard & references',64,42,1080,52,33,C.white,true);txt(s,'Live dashboard',66,111,220,23,14,C.mint,true);txt(s,'https://olist-delivery-risk-sandra.streamlit.app/',66,143,1100,33,22,C.gold,true);txt(s,'Interactive Streamlit dashboard (Streamlit, n.d.) · Human review only · Course prototype',66,180,1100,25,14,'#D5E4EE');
    const refs=[
      'Olist. (2018). Brazilian E-Commerce Public Dataset [Data set]. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce',
      'Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30, 4765–4774. https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html',
      'Fairlearn contributors. (n.d.). Common fairness metrics. Retrieved November 29, 2026, from https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html',
      'Tabassi, E. (2023). Artificial intelligence risk management framework (AI RMF 1.0) (NIST AI 100-1). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.AI.100-1',
      'Streamlit. (n.d.). Build advanced dashboards. Streamlit Docs. Retrieved November 30, 2026, from https://docs.streamlit.io/develop/concepts/design/dashboards'
    ];
    refs.forEach((r,i)=>{circle(s,72,225+i*88,22,i===0?C.mint:C.gold);txt(s,r,110,222+i*88,1095,68,14,C.white,false);});
    note(s,'The live dashboard is deployed at https://olist-delivery-risk-sandra.streamlit.app/. NXU-style APA references for public sources: Olist (2018), Lundberg and Lee (2017), Fairlearn contributors (n.d.; retrieved November 29, 2026), Tabassi (2023), and Streamlit (n.d.; retrieved November 30, 2026). Internal course traceability: Module 1 Vision and Ethical AI Charter; Module 2 Project Overview and Privacy Plan; Module 4 Model Validation Report.');
  }
  return p;
}

function THR(){return (THR_value).toFixed(3)}
const THR_value=M.threshold;

function buildQA(p){
  // Q&A 1
  {
    const s=newSlide(p,C.navy);txt(s,'Q&A BACKUP  /  MODEL DETAILS',64,54,900,25,14,C.mint,true);txt(s,'How the test was protected',64,108,1050,58,36,C.white,true);
    const steps=[['70%','Training','67,529 orders'],['10%','Validation','9,647 orders'],['20%','Final test','19,294 later orders']];
    steps.forEach((a,i)=>{const x=80+i*400;box(s,x,250,330,190,'#193B56','roundRect',14);txt(s,a[0],x+26,275,260,55,36,[C.mint,C.gold,C.white][i],true);txt(s,a[1],x+26,341,270,32,22,C.white,true);txt(s,a[2],x+26,388,270,24,15,'#BFD0DD');});
    txt(s,'Threshold tuning used the middle slice; the later test was not used to choose it.',86,505,1090,53,22,C.white,true);
    note(s,'Test span: 2018-05-26 to 2018-08-29. The validation threshold was optimized for F2 with beta 2.');
  }
  // Q&A 2
  {
    const s=newSlide(p);head(s,'Q&A backup','Why recall was prioritized—and what it costs','F2 weights recall more than precision; business acceptance still requires capacity and cost review.',16,'Source: Module 4 metrics.json');
    const y0=210;const data=[['0.50 threshold','0.063','0.080','796'],[`Validation ${THR()}`,'0.909','0.071','12,981']];
    txt(s,'Threshold',105,y0,260,30,16,C.teal,true);txt(s,'Recall',430,y0,170,30,16,C.teal,true);txt(s,'Precision',650,y0,170,30,16,C.teal,true);txt(s,'Flagged orders',900,y0,260,30,16,C.teal,true);
    data.forEach((r,i)=>{const y=262+i*90;rule(s,92,y+62,1080,C.line,1);txt(s,r[0],105,y,280,32,21,C.navy,true);txt(s,`${(Number(r[1])*100).toFixed(1)}%`,430,y,170,32,22,C.teal,true);txt(s,`${(Number(r[2])*100).toFixed(1)}%`,650,y,170,32,22,C.gold,true);txt(s,r[3],900,y,230,32,22,C.navy,true);});
    txt(s,'Selected model: Logistic Regression · test ROC-AUC 0.698 · PR-AUC 0.090',105,494,1030,32,18,C.muted,true);
    note(s,'Training-only expanding TimeSeriesSplit, 3 folds. Coarse C: .1, 1, 10; fine C around winner .0333, .1, .3. Logistic selected by average precision. Random Forest included as comparator but fixed hyperparameters.');
  }
  // Q&A 3 fairness
  {
    const s=newSlide(p);head(s,'Q&A backup','Regional fairness metrics are service diagnostics','Protected demographic fields are absent from Olist; no protected-group fairness result can be reported.',17,'Source: Module 4 Fairness Metrics Report; Fairlearn');
    const fs=M.fairness_summary;metric(s,'Region flag-rate spread','35.9 pp',86,235,300,C.gold,'Demographic-parity-style difference across regions');metric(s,'Min / max flag rate','0.636',440,235,300,C.teal,'Disparate-impact-style ratio across regions');metric(s,'Equalized-odds gap','37.6 pp',795,235,300,C.navy,'Largest TPR or FPR range across regions');
    box(s,100,434,1080,116,'#FCEFE1','roundRect',13);txt(s,'Why no mitigation?',130,453,270,27,17,C.navy,true);txt(s,'No protected attributes; region may proxy for infrastructure or service access. Arbitrary region-based threshold changes could shift errors without fixing service conditions.',130,490,1010,43,17,C.ink);
    note(s,`Measured at threshold ${THR()}. Metrics: DP difference ${fs.regional_demographic_parity_difference.toFixed(3)}, disparate impact ${fs.regional_disparate_impact_ratio.toFixed(3)}, equalized odds gap ${fs.regional_equalized_odds_gap.toFixed(3)}. Treat small groups cautiously.`);
  }
  // Q&A 4 XAI
  {
    const s=newSlide(p);head(s,'Q&A backup','SHAP explains score contributions—not causation','Grouped SHAP reconciles one-hot encoded fields with business concepts.',18,'Source: Module 4 analysis; Lundberg & Lee (2017)');
    addImage(s,'shap_local.png',60,190,650,400,'Grouped local SHAP waterfall example');
    txt(s,'Global ranking',770,218,385,28,17,C.teal,true);txt(s,'1  Purchase month\n2  Planned delivery promise\n3  Customer macroregion',770,263,410,113,23,C.navy,true);rule(s,770,398,360,C.line);txt(s,'Sensitivity varied promise lead time by ±3 days on 200 test orders. This is not customer recourse and does not imply a causal intervention.',770,425,400,100,17,C.muted);
    note(s,'Counterfactual search found score movement relative to the threshold; a changed promise after checkout is not an actionable intervention. Attribution can be shared across correlated fields.');
  }
  // Q&A 5 Governance
  {
    const s=newSlide(p,C.navy);txt(s,'Q&A BACKUP  /  GOVERNANCE',64,54,900,25,14,C.mint,true);txt(s,'Release gates and monitoring',64,108,1050,58,36,C.white,true);
    const gates=[['Before any pilot','Fresh temporal evaluation\nAcceptable alert volume\nPrivacy and ethics approval'],['During review','Human decision owner\nFalse-positive / false-negative review\nRegional operational checks'],['After release approval','Matured-order recall & precision\nInput and prevalence drift\nRollback trigger']];
    gates.forEach((a,i)=>{const x=70+i*400;box(s,x,220,350,250,'#193B56','roundRect',14);txt(s,a[0],x+25,246,300,30,19,[C.mint,C.gold,C.white][i],true);txt(s,a[1],x+25,302,300,120,18,C.white);});
    txt(s,'Current status: course prototype · 2016–2018 dataset · not approved for operational use',78,540,1110,52,19,'#F2C9A4',true);
    note(s,'Trace to Module 1 risk register, Module 2 data governance, and Module 4 model card. Include threshold alert capacity and fresh data validation as release blockers.');
  }
  // Q&A 6 MLflow model management
  {
    const s=newSlide(p);head(s,'Q&A backup · MLflow','Experiment tracking is recorded; reviewer access is local','The recorded run captures the model decision trail, but its tracking store is not hosted for public review.',20,'Source: Module 4 Experiment Tracking record; metrics.json');
    const rows=[
      ['Experiment run','d91dc4248b0a4251a01d135bbd4b899c'],
      ['Registered model','OlistDeliveryRisk · version 2 · Staging (review only)'],
      ['Logged evidence','Data identity, time split, threshold, metrics, fairness checks, SHAP figures, model artifact'],
      ['Tracking store','Local SQLite + local artifacts; excluded from GitHub, so the run is not publicly inspectable']
    ];
    rows.forEach((r,i)=>{const y=216+i*88;txt(s,r[0],82,y,220,28,15,C.teal,true);txt(s,r[1],322,y,865,60,17,C.navy,i===0);rule(s,82,y+66,1100,C.line,1);});
    box(s,82,584,1100,58,'#FCEFE1','roundRect',10);txt(s,'Final Project follow-through: provide accessible run evidence and record code, data, environment, and model-version lineage.',105,598,1055,30,15,C.navy,true,'center');
    note(s,'MLflow record from module4/docs/experiment_tracking.md. Run ID d91dc4248b0a4251a01d135bbd4b899c; model OlistDeliveryRisk version 2, Staging. The tracking URI is a local SQLite file under module4 and artifacts are local under module4/mlruns. Do not describe this as a public tracking link. For the Final Project, improve reviewer access and lineage while retaining privacy controls.');
  }
  return p;
}

async function exportDeck(p,name){
  const candidate=path.join(BUILD,`${name}.candidate.pptx`);const final=path.join(OUT,`${name}.pptx`);
  const pptx=await PresentationFile.exportPptx(p);await pptx.save(candidate);
  for(let i=0;i<p.slides.items.length;i++){
    const png=await p.slides.items[i].export({format:'png',scale:1});
    await fs.writeFile(path.join(BUILD,`${name}-slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
  }
  const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
  const fin=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:final,pythonExecutable:'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],explicitTotalSlideCount:p.slides.items.length,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:path.join(BUILD,`${name}.reviewed.validation.json`)});
  return {final,fin};
}

const main=buildMain();buildQA(main);
  console.log(JSON.stringify({submission:await exportDeck(main,'Module5_Delivery_Risk_Final_Submission')},null,2));
