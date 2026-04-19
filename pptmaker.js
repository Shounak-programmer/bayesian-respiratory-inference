const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fs = require("fs");

// ── Icon helpers ─────────────────────────────────────────────────────────────
const { FaBrain, FaNetworkWired, FaFlask, FaChartBar, FaCode, FaUsers,
        FaCheckCircle, FaArrowRight, FaDatabase, FaCog, FaLightbulb,
        FaHeartbeat, FaLayerGroup, FaProjectDiagram } = require("react-icons/fa");

function renderIconSvg(IconComponent, color = "#FFFFFF", size = 256) {
  return ReactDOMServer.renderToStaticMarkup(
    React.createElement(IconComponent, { color, size: String(size) })
  );
}
async function iconBase64(IconComponent, color, size = 256) {
  const svg = renderIconSvg(IconComponent, color, size);
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// ── Colour palette ────────────────────────────────────────────────────────────
const C = {
  navy:    "0A1628",  // dominant dark bg
  navyMid: "0F2040",  // card bg
  blue:    "1E5FA8",  // secondary
  cyan:    "0EA5E9",  // accent 1
  teal:    "0D9488",  // accent 2
  amber:   "F59E0B",  // accent 3 (approximate / warning)
  red:     "EF4444",  // danger / root nodes
  white:   "FFFFFF",
  offwhite:"E2E8F0",
  muted:   "94A3B8",
  slate:   "1E293B",
  lightBg: "F0F7FF",  // light content slides
  cardBg:  "FFFFFF",
};

const makeShadow = () => ({
  type: "outer", color: "000000", opacity: 0.18, blur: 8, offset: 3, angle: 135
});

// ── Main ─────────────────────────────────────────────────────────────────────
(async () => {
  const pres = new pptxgen();
  pres.layout  = "LAYOUT_16x9";
  pres.author  = "Shounak Chatterjee, Sumit Patra, Khairun Khatun, Shristi Pal";
  pres.title   = "Bayesian Network Inference – Respiratory Disease";

  // Pre-render icons
  const iNet   = await iconBase64(FaProjectDiagram, C.cyan);
  const iFlask = await iconBase64(FaFlask, C.teal);
  const iChart = await iconBase64(FaChartBar, C.amber);
  const iCode  = await iconBase64(FaCode, C.cyan);
  const iHeart = await iconBase64(FaHeartbeat, C.red);
  const iCheck = await iconBase64(FaCheckCircle, C.teal);
  const iLight = await iconBase64(FaLightbulb, C.amber);
  const iBrain = await iconBase64(FaBrain, C.cyan);
  const iLayer = await iconBase64(FaLayerGroup, C.cyan);
  const iDB    = await iconBase64(FaDatabase, C.teal);
  const iCog   = await iconBase64(FaCog, C.amber);

  // Network & chart images
  const netImg   = "image/png;base64," + fs.readFileSync("outputs/network_structure.png").toString("base64");
  const benchImg = "image/png;base64," + fs.readFileSync("outputs/results_table.png").toString("base64");
  const convImg  = "image/png;base64," + fs.readFileSync("outputs/convergence_study.png").toString("base64");

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 1 – Title
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.navy };

    // Left accent bar
    sl.addShape(pres.shapes.RECTANGLE, { x:0, y:0, w:0.18, h:5.625, fill:{color: C.cyan} });

    // Decorative circles (depth)
    sl.addShape(pres.shapes.OVAL, { x:7.5, y:-0.8, w:4, h:4,
      fill:{color:"1E5FA8", transparency:75}, line:{color:"1E5FA8", transparency:75} });
    sl.addShape(pres.shapes.OVAL, { x:8.5, y:2.8, w:2.5, h:2.5,
      fill:{color:"0EA5E9", transparency:82}, line:{color:"0EA5E9", transparency:82} });

    // Icon
    sl.addImage({ data: iBrain, x:0.5, y:0.55, w:0.7, h:0.7 });

    // Tag line
    sl.addText("ARTIFICIAL INTELLIGENCE  ·  PROBABILISTIC REASONING", {
      x:1.35, y:0.55, w:7.5, h:0.45,
      fontSize:9.5, color:C.cyan, bold:true, charSpacing:2.5, margin:0
    });

    // Title
    sl.addText([
      { text:"Bayesian Network", options:{breakLine:true} },
      { text:"Inference Engine", options:{breakLine:true} },
    ], {
      x:0.5, y:1.25, w:8.5, h:2.1,
      fontSize:48, bold:true, color:C.white,
      fontFace:"Calibri"
    });

    // Subtitle
    sl.addText("Respiratory Disease Diagnosis  ·  Exact & Approximate Methods", {
      x:0.5, y:3.4, w:8.5, h:0.5,
      fontSize:15, color:C.offwhite, fontFace:"Calibri Light"
    });

    // Team pill
    sl.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x:0.5, y:4.15, w:6.5, h:0.85,
      fill:{color:C.slate}, line:{color:C.blue, pt:1}, rectRadius:0.08
    });
    sl.addText([
      { text:"Team: ", options:{bold:true, color:C.cyan} },
      { text:"Shounak Chatterjee (103)  ·  Sumit Patra (061)  ·  Khairun Khatun (089)  ·  Shristi Pal (069)",
        options:{color:C.offwhite} }
    ], { x:0.6, y:4.18, w:6.3, h:0.8, fontSize:11, margin:0 });

    // Course label
    sl.addText("Fundamentals of AI & Knowledge Representation", {
      x:0.5, y:5.1, w:8, h:0.3,
      fontSize:9, color:C.muted, italic:true
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 2 – Agenda
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.lightBg };

    sl.addText("AGENDA", {
      x:0.5, y:0.3, w:9, h:0.4,
      fontSize:10, color:C.cyan, bold:true, charSpacing:4, margin:0
    });
    sl.addText("What We'll Cover", {
      x:0.5, y:0.7, w:9, h:0.65,
      fontSize:28, bold:true, color:C.navy, fontFace:"Calibri"
    });

    const items = [
      { num:"01", title:"Project Overview",       sub:"Goals, domain, dataset engineering", icon: iHeart },
      { num:"02", title:"Network Architecture",   sub:"7-node DAG, CPDs, causal structure",  icon: iNet   },
      { num:"03", title:"Inference Algorithms",   sub:"VE, BP, Likelihood Weighting, RS",     icon: iFlask },
      { num:"04", title:"Medical Reasoning",      sub:"Predictive, diagnostic, intercausal",  icon: iBrain },
      { num:"05", title:"Results & Benchmark",    sub:"Speed, accuracy, convergence",         icon: iChart },
      { num:"06", title:"Conclusions",            sub:"Key findings & future work",           icon: iLight },
    ];

    const cols = [[0,1,2],[3,4,5]];
    const startX = [0.4, 5.2];
    const startY = 1.6;
    const cardH  = 0.88, cardW = 4.4, gap = 0.98;

    cols.forEach((col, ci) => {
      col.forEach((idx, ri) => {
        const item = items[idx];
        const x = startX[ci], y = startY + ri * gap;
        sl.addShape(pres.shapes.RECTANGLE, {
          x, y, w:cardW, h:cardH,
          fill:{color:C.white}, shadow: makeShadow(),
          line:{color:"D1E5FF", pt:1}
        });
        // Number badge
        sl.addShape(pres.shapes.OVAL, {
          x:x+0.12, y:y+0.18, w:0.52, h:0.52,
          fill:{color:C.navy}, line:{color:C.navy}
        });
        sl.addText(item.num, {
          x:x+0.12, y:y+0.18, w:0.52, h:0.52,
          fontSize:10, bold:true, color:C.cyan, align:"center", valign:"middle", margin:0
        });
        sl.addText(item.title, {
          x:x+0.75, y:y+0.1, w:3.5, h:0.4,
          fontSize:13, bold:true, color:C.navy, margin:0
        });
        sl.addText(item.sub, {
          x:x+0.75, y:y+0.48, w:3.5, h:0.35,
          fontSize:10, color:C.muted, margin:0
        });
      });
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 3 – Project Overview
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.navy };

    sl.addText("01  ·  PROJECT OVERVIEW", {
      x:0.5, y:0.3, w:9, h:0.4,
      fontSize:10, color:C.cyan, bold:true, charSpacing:3, margin:0
    });
    sl.addText("Goals & Motivation", {
      x:0.5, y:0.72, w:9, h:0.6,
      fontSize:30, bold:true, color:C.white, fontFace:"Calibri"
    });

    // Big stat cards
    const stats = [
      { val:"7", label:"Network Nodes", sub:"clinically meaningful", col:C.cyan },
      { val:"4", label:"Algorithms",    sub:"exact + approximate",   col:C.teal },
      { val:"5", label:"Scenarios",     sub:"benchmark queries",      col:C.amber },
      { val:"10K", label:"Synthetic Patients", sub:"training dataset", col:"8B5CF6" },
    ];

    stats.forEach((s,i) => {
      const x = 0.4 + i*2.38;
      sl.addShape(pres.shapes.RECTANGLE, {
        x, y:1.55, w:2.15, h:1.55,
        fill:{color:C.navyMid}, line:{color:s.col, pt:1.5}, shadow: makeShadow()
      });
      sl.addShape(pres.shapes.RECTANGLE, { x, y:1.55, w:2.15, h:0.07, fill:{color:s.col}, line:{color:s.col} });
      sl.addText(s.val, {
        x, y:1.68, w:2.15, h:0.62,
        fontSize:38, bold:true, color:s.col, align:"center", margin:0
      });
      sl.addText(s.label, {
        x, y:2.3, w:2.15, h:0.38,
        fontSize:11, bold:true, color:C.white, align:"center", margin:0
      });
      sl.addText(s.sub, {
        x, y:2.65, w:2.15, h:0.35,
        fontSize:9, color:C.muted, align:"center", margin:0
      });
    });

    // Objective box
    sl.addShape(pres.shapes.RECTANGLE, {
      x:0.4, y:3.3, w:9.2, h:1.7,
      fill:{color:C.navyMid}, line:{color:C.blue, pt:1}
    });
    sl.addImage({ data: iLight, x:0.62, y:3.52, w:0.45, h:0.45 });
    sl.addText("Objective", {
      x:1.2, y:3.38, w:7.5, h:0.42,
      fontSize:13, bold:true, color:C.amber, margin:0
    });
    sl.addText(
      "Design, implement, and rigorously benchmark a Bayesian Network inference engine for respiratory disease diagnosis. " +
      "By focusing purely on probabilistic graphical models — eliminating ad-hoc ML classifiers — the system achieves full " +
      "explainability, clinically grounded probabilistic outputs, and the ability to reason both forward (predictive) and backward (diagnostic).",
      { x:1.2, y:3.78, w:8.2, h:1.1, fontSize:12, color:C.offwhite, margin:0 }
    );
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 4 – Network Architecture
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.lightBg };

    sl.addText("02  ·  NETWORK ARCHITECTURE", {
      x:0.5, y:0.25, w:9, h:0.38,
      fontSize:10, color:C.blue, bold:true, charSpacing:3, margin:0
    });
    sl.addText("7-Node Directed Acyclic Graph", {
      x:0.5, y:0.6, w:9, h:0.6,
      fontSize:28, bold:true, color:C.navy, fontFace:"Calibri"
    });

    // Network image – left side
    sl.addShape(pres.shapes.RECTANGLE, {
      x:0.4, y:1.35, w:5.5, h:3.8,
      fill:{color:C.white}, shadow: makeShadow(), line:{color:"D1E5FF", pt:1}
    });
    sl.addImage({ data: netImg, x:0.45, y:1.4, w:5.4, h:3.7, sizing:{type:"contain",w:5.4,h:3.7} });

    // Node legend right side
    const layers = [
      { label:"Root — Risk Factors", color:C.red,   nodes:["Smoking","AirQuality","Genetics"] },
      { label:"Hidden — Diseases",   color:C.amber,  nodes:["Asthma","Bronchitis"] },
      { label:"Leaf — Symptoms",     color:"10B981", nodes:["Dyspnea","Cough"] },
    ];

    let ry = 1.4;
    layers.forEach(layer => {
      sl.addShape(pres.shapes.RECTANGLE, { x:6.1, y:ry, w:0.07, h:0.95,
        fill:{color:layer.color}, line:{color:layer.color} });
      sl.addText(layer.label, {
        x:6.28, y:ry, w:3.4, h:0.35,
        fontSize:11, bold:true, color:C.navy, margin:0
      });
      sl.addText(layer.nodes.join("  ·  "), {
        x:6.28, y:ry+0.35, w:3.4, h:0.35,
        fontSize:10, color:C.muted, margin:0
      });
      ry += 1.12;
    });

    // Key structural stats
    const kfacts = [
      ["9 Edges","Causal links"],
      ["Max in-degree 3","Asthma node"],
      ["34 CPD params","Total parameters"],
      ["Treewidth 3","Graph complexity"],
    ];
    kfacts.forEach(([k,v],i) => {
      const x = 6.1 + (i%2)*1.85, y = 4.55 + Math.floor(i/2)*0.5;
      sl.addShape(pres.shapes.RECTANGLE, {
        x, y, w:1.72, h:0.42,
        fill:{color:C.slate}, line:{color:C.blue, pt:1}
      });
      sl.addText(k, { x:x+0.1, y:y+0.02, w:1.55, h:0.22, fontSize:11, bold:true, color:C.cyan, margin:0 });
      sl.addText(v, { x:x+0.1, y:y+0.22, w:1.55, h:0.18, fontSize:9,  color:C.muted, margin:0 });
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 5 – CPDs & Data Engineering
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.navy };

    sl.addText("02  ·  NETWORK ARCHITECTURE", {
      x:0.5, y:0.25, w:9, h:0.38,
      fontSize:10, color:C.cyan, bold:true, charSpacing:3, margin:0
    });
    sl.addText("Conditional Probability Tables & Data Engineering", {
      x:0.5, y:0.62, w:9.2, h:0.6,
      fontSize:24, bold:true, color:C.white
    });

    // CPD example table
    sl.addShape(pres.shapes.RECTANGLE, {
      x:0.4, y:1.38, w:5.5, h:3.85,
      fill:{color:C.navyMid}, line:{color:C.blue, pt:1}
    });
    sl.addText("P(Asthma | Smoking, Air Quality, Genetics)  — sample CPT rows", {
      x:0.55, y:1.45, w:5.2, h:0.35,
      fontSize:10, bold:true, color:C.cyan, margin:0
    });

    const hdrs = [["Smoking","AirQuality","Genetics","P(Asthma=Yes)"]];
    const rows = [
      ["Yes","Poor","High","0.85"],
      ["Yes","Poor","Low", "0.65"],
      ["Yes","Good","High","0.70"],
      ["Yes","Good","Low", "0.45"],
      ["No", "Poor","High","0.60"],
      ["No", "Poor","Low", "0.40"],
      ["No", "Good","High","0.35"],
      ["No", "Good","Low", "0.15"],
    ];

    const tblData = [
      hdrs[0].map(h => ({
        text: h,
        options: { bold:true, color:C.white, fill:{color:C.navy}, align:"center",
                   fontSize:10, border:[{pt:1,color:C.blue},{pt:1,color:C.blue},{pt:1,color:C.blue},{pt:1,color:C.blue}] }
      })),
      ...rows.map((r,ri) => r.map((cell,ci) => ({
        text: cell,
        options: {
          color: ci===3 ? C.cyan : C.offwhite,
          bold: ci===3,
          fill:{ color: ri%2===0 ? C.navyMid : "0D1B33" },
          align:"center", fontSize:10,
          border:[{pt:1,color:"1E3A5F"},{pt:1,color:"1E3A5F"},{pt:1,color:"1E3A5F"},{pt:1,color:"1E3A5F"}]
        }
      })))
    ];
    sl.addTable(tblData, { x:0.55, y:1.88, w:5.2, h:3.2, colW:[1.12,1.12,1.12,1.84] });

    // Data engineering cards
    const deCards = [
      { icon:iDB, title:"Synthetic Dataset",
        body:"10,000 patient profiles generated with realistic correlations; Laplace noise injected for real-world imperfection." },
      { icon:iCog, title:"Parameter Learning",
        body:"CPDs learned via Bayesian Estimator with Laplace smoothing (BDeu prior) — prevents zero-probability from sparse configs." },
      { icon:iCheck, title:"Model Validation",
        body:"pgmpy model.check_model() passed: all CPDs sum to 1, no d-separation violations, valid DAG topology." },
    ];

    deCards.forEach((c,i) => {
      const y = 1.38 + i*1.38;
      sl.addShape(pres.shapes.RECTANGLE, {
        x:6.1, y, w:3.6, h:1.25,
        fill:{color:C.navyMid}, line:{color:C.blue, pt:1}
      });
      sl.addImage({ data:c.icon, x:6.2, y:y+0.12, w:0.38, h:0.38 });
      sl.addText(c.title, { x:6.68, y:y+0.1, w:2.9, h:0.35, fontSize:12, bold:true, color:C.white, margin:0 });
      sl.addText(c.body,  { x:6.2,  y:y+0.5, w:3.35, h:0.7, fontSize:10, color:C.muted, margin:0 });
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 6 – Inference Algorithms
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.lightBg };

    sl.addText("03  ·  INFERENCE ALGORITHMS", {
      x:0.5, y:0.25, w:9, h:0.38,
      fontSize:10, color:C.blue, bold:true, charSpacing:3, margin:0
    });
    sl.addText("4 Methods — Exact vs Approximate", {
      x:0.5, y:0.62, w:9, h:0.6,
      fontSize:28, bold:true, color:C.navy, fontFace:"Calibri"
    });

    const algos = [
      { type:"EXACT", typeCol:C.blue,
        name:"Variable Elimination",
        desc:"Eliminates non-query variables via factor products & marginalisation. MinFill heuristic orders operations for minimum intermediate state. Serves as gold-standard ground truth.",
        badges:[{t:"Exact",col:C.blue},{t:"~2–4 ms",col:C.teal},{t:"MAE = 0",col:"10B981"}] },
      { type:"EXACT", typeCol:C.blue,
        name:"Belief Propagation",
        desc:"Constructs a Junction Tree and passes messages between cliques. Efficient when multiple queries share the same evidence. Exact for this polytree-like structure.",
        badges:[{t:"Exact",col:C.blue},{t:"~5–8 ms",col:C.teal},{t:"Multi-query",col:"10B981"}] },
      { type:"APPROXIMATE", typeCol:C.amber,
        name:"Likelihood Weighting",
        desc:"Importance sampling that fixes observed variables and weights each sample by P(evidence). 25× faster than Rejection Sampling with equal accuracy.",
        badges:[{t:"Approx",col:C.amber},{t:"~60 ms",col:C.teal},{t:"MAE≈0.004",col:C.amber}] },
      { type:"APPROXIMATE", typeCol:C.red,
        name:"Rejection Sampling",
        desc:"Forward-samples from joint distribution and discards evidence-inconsistent samples. Simple pedagogical baseline — catastrophically slow when P(evidence) is tiny.",
        badges:[{t:"Approx",col:C.amber},{t:"~2,600 ms",col:C.red},{t:"Baseline only",col:C.red}] },
    ];

    const positions = [[0.4,1.45],[5.1,1.45],[0.4,3.6],[5.1,3.6]];
    const cw = 4.4, ch = 1.85;

    algos.forEach((a,i) => {
      const [x,y] = positions[i];
      sl.addShape(pres.shapes.RECTANGLE, {
        x, y, w:cw, h:ch,
        fill:{color:C.white}, shadow:makeShadow(), line:{color:"D1E5FF", pt:1}
      });
      // Top accent
      sl.addShape(pres.shapes.RECTANGLE, { x, y, w:cw, h:0.07, fill:{color:a.typeCol}, line:{color:a.typeCol} });
      // Type label
      sl.addText(a.type, {
        x:x+0.15, y:y+0.12, w:1.8, h:0.28,
        fontSize:9, bold:true, color:a.typeCol, charSpacing:1.5, margin:0
      });
      sl.addText(a.name, {
        x:x+0.15, y:y+0.38, w:cw-0.3, h:0.4,
        fontSize:14, bold:true, color:C.navy, margin:0
      });
      sl.addText(a.desc, {
        x:x+0.15, y:y+0.76, w:cw-0.3, h:0.72,
        fontSize:10, color:"475569", margin:0
      });
      // Badges
      let bx = x+0.15;
      a.badges.forEach(b => {
        const bw = b.t.length*0.082+0.22;
        sl.addShape(pres.shapes.ROUNDED_RECTANGLE, {
          x:bx, y:y+ch-0.38, w:bw, h:0.28,
          fill:{color:"F1F5F9"}, line:{color:b.col, pt:1}, rectRadius:0.04
        });
        sl.addText(b.t, {
          x:bx, y:y+ch-0.38, w:bw, h:0.28,
          fontSize:9, bold:true, color:b.col, align:"center", valign:"middle", margin:0
        });
        bx += bw+0.1;
      });
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 7 – Medical Reasoning Types
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.navy };

    sl.addText("04  ·  MEDICAL REASONING", {
      x:0.5, y:0.25, w:9, h:0.38,
      fontSize:10, color:C.cyan, bold:true, charSpacing:3, margin:0
    });
    sl.addText("Three Types of Inference", {
      x:0.5, y:0.62, w:9, h:0.6,
      fontSize:30, bold:true, color:C.white, fontFace:"Calibri"
    });

    const scenarios = [
      {
        type:"PREDICTIVE  (Cause → Effect)",
        typeCol:C.cyan, icon:iFlask,
        query:"P(Asthma | Smoking=Yes, AirQuality=Poor)",
        result:"P(Asthma=Yes) = 0.69",
        insight:"A smoker exposed to poor air has a 69% asthma risk — 3.5× the base rate of 20%, confirming the compounding effect of both risk factors.",
        probBar:69
      },
      {
        type:"DIAGNOSTIC  (Effect → Cause)",
        typeCol:C.teal, icon:iBrain,
        query:"P(Asthma, Bronchitis | Dyspnea=Yes, Cough=Yes)",
        result:"P(Asthma=Yes)=0.70  ·  P(Bronchitis=Yes)=0.72",
        insight:"When a patient presents with both shortness of breath and cough, the posterior probability of both underlying diseases rises sharply.",
        probBar:70
      },
      {
        type:"INTERCAUSAL  (Explaining Away)",
        typeCol:C.amber, icon:iLight,
        query:"P(Genetics | Asthma=Yes, Smoking=No)",
        result:"P(Genetics=High) = 0.31  (vs 0.20 prior)",
        insight:"Given confirmed asthma in a non-smoker, the genetic risk factor posterior rises 55% above baseline — the network explains away the disease through genetics.",
        probBar:31
      },
    ];

    scenarios.forEach((s,i) => {
      const y = 1.42 + i * 1.35;
      sl.addShape(pres.shapes.RECTANGLE, {
        x:0.4, y, w:9.2, h:1.22,
        fill:{color:C.navyMid}, line:{color:s.typeCol, pt:1.5}
      });
      // Left accent
      sl.addShape(pres.shapes.RECTANGLE, {
        x:0.4, y, w:0.07, h:1.22, fill:{color:s.typeCol}, line:{color:s.typeCol}
      });
      sl.addText(s.type, {
        x:0.65, y:y+0.1, w:5, h:0.3,
        fontSize:10, bold:true, color:s.typeCol, charSpacing:1, margin:0
      });
      sl.addText(s.query, {
        x:0.65, y:y+0.38, w:5.6, h:0.3,
        fontSize:12, bold:true, color:C.white, fontFace:"Consolas", margin:0
      });
      sl.addText(s.result, {
        x:0.65, y:y+0.7, w:5.6, h:0.3,
        fontSize:11, color:C.offwhite, italic:true, margin:0
      });
      sl.addText(s.insight, {
        x:6.45, y:y+0.1, w:3.05, h:1.05,
        fontSize:10, color:C.muted, margin:0
      });
      // Prob gauge
      sl.addShape(pres.shapes.RECTANGLE, {
        x:6.42, y:y+0.88, w:2.9, h:0.15,
        fill:{color:"1E293B"}, line:{color:"1E293B"}
      });
      sl.addShape(pres.shapes.RECTANGLE, {
        x:6.42, y:y+0.88, w:2.9*(s.probBar/100), h:0.15,
        fill:{color:s.typeCol}, line:{color:s.typeCol}
      });
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 8 – Benchmark Results
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.lightBg };

    sl.addText("05  ·  RESULTS & BENCHMARK", {
      x:0.5, y:0.25, w:9, h:0.38,
      fontSize:10, color:C.blue, bold:true, charSpacing:3, margin:0
    });
    sl.addText("Speed, Accuracy & Trade-offs", {
      x:0.5, y:0.62, w:9, h:0.6,
      fontSize:28, bold:true, color:C.navy, fontFace:"Calibri"
    });

    // benchmark chart image
    sl.addShape(pres.shapes.RECTANGLE, {
      x:0.4, y:1.35, w:9.2, h:3.6,
      fill:{color:C.white}, shadow:makeShadow(), line:{color:"D1E5FF", pt:1}
    });
    sl.addImage({ data:benchImg, x:0.45, y:1.4, w:9.1, h:3.5, sizing:{type:"contain",w:9.1,h:3.5} });

    // Insight banner
    sl.addShape(pres.shapes.RECTANGLE, {
      x:0.4, y:5.05, w:9.2, h:0.43,
      fill:{color:"EFF6FF"}, line:{color:C.blue, pt:1}
    });
    sl.addImage({ data:iLight, x:0.55, y:5.1, w:0.3, h:0.3 });
    sl.addText(
      "Key finding: Exact methods achieve perfect accuracy (MAE=0) in <8 ms. Likelihood Weighting is 43× faster than Rejection Sampling at equal precision.",
      { x:0.95, y:5.08, w:8.5, h:0.38, fontSize:11, color:C.navy, bold:false, margin:0 }
    );
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 9 – Convergence Study
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.navy };

    sl.addText("05  ·  RESULTS & BENCHMARK", {
      x:0.5, y:0.25, w:9, h:0.38,
      fontSize:10, color:C.cyan, bold:true, charSpacing:3, margin:0
    });
    sl.addText("Likelihood Weighting — Convergence Study", {
      x:0.5, y:0.62, w:9, h:0.6,
      fontSize:26, bold:true, color:C.white, fontFace:"Calibri"
    });

    // convergence chart
    sl.addShape(pres.shapes.RECTANGLE, {
      x:0.4, y:1.35, w:6.0, h:3.55,
      fill:{color:C.navyMid}, shadow:makeShadow(), line:{color:C.blue, pt:1}
    });
    sl.addImage({ data:convImg, x:0.45, y:1.4, w:5.9, h:3.45, sizing:{type:"contain",w:5.9,h:3.45} });

    // Data table
    const convData = [
      [{ text:"Samples", options:{bold:true,color:C.white,fill:{color:C.navy},align:"center",fontSize:10,border:[{pt:1,color:C.blue},{pt:1,color:C.blue},{pt:1,color:C.blue},{pt:1,color:C.blue}]} },
       { text:"MAE",     options:{bold:true,color:C.white,fill:{color:C.navy},align:"center",fontSize:10,border:[{pt:1,color:C.blue},{pt:1,color:C.blue},{pt:1,color:C.blue},{pt:1,color:C.blue}]} },
       { text:"Time (ms)",options:{bold:true,color:C.white,fill:{color:C.navy},align:"center",fontSize:10,border:[{pt:1,color:C.blue},{pt:1,color:C.blue},{pt:1,color:C.blue},{pt:1,color:C.blue}]} }],
      ...[ ["500","0.0228","17"],["1,000","0.0180","15"],["5,000","0.0061","31"],["10,000","0.0036","56"],["25,000","0.0011","133"] ]
        .map((r,ri)=>r.map(cell=>({
          text:cell,
          options:{color:C.cyan,fill:{color:ri%2===0?C.navyMid:"0D1B33"},align:"center",fontSize:10,
            border:[{pt:1,color:"1E3A5F"},{pt:1,color:"1E3A5F"},{pt:1,color:"1E3A5F"},{pt:1,color:"1E3A5F"}]}
        })))
    ];
    sl.addTable(convData, { x:6.6, y:1.45, w:3.0, h:2.85, colW:[0.95,0.95,1.1] });

    // Formula card
    sl.addShape(pres.shapes.RECTANGLE, {
      x:6.6, y:4.45, w:3.0, h:0.85,
      fill:{color:C.navyMid}, line:{color:C.amber, pt:1}
    });
    sl.addText("O(1/√n) convergence", {
      x:6.7, y:4.52, w:2.8, h:0.35,
      fontSize:13, bold:true, color:C.amber, align:"center", margin:0
    });
    sl.addText("Error halves every 4× sample increase", {
      x:6.7, y:4.84, w:2.8, h:0.35,
      fontSize:10, color:C.muted, align:"center", margin:0
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 10 – Algorithm Comparison Table
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.lightBg };

    sl.addText("05  ·  RESULTS & BENCHMARK", {
      x:0.5, y:0.25, w:9, h:0.38,
      fontSize:10, color:C.blue, bold:true, charSpacing:3, margin:0
    });
    sl.addText("Full Algorithm Comparison", {
      x:0.5, y:0.62, w:9, h:0.6,
      fontSize:28, bold:true, color:C.navy, fontFace:"Calibri"
    });

    const colW = [2.2,1.1,1.3,1.3,1.9,2.1];
    const makeCell = (text, opts={}) => ({
      text,
      options: {
        fontSize:11, align:"center", border:[{pt:1,color:"D1E5FF"},{pt:1,color:"D1E5FF"},{pt:1,color:"D1E5FF"},{pt:1,color:"D1E5FF"}],
        ...opts
      }
    });

    const tblData = [
      ["Method","Type","Accuracy","Speed","Scales with","Best for"].map(h =>
        makeCell(h,{bold:true,color:C.white,fill:{color:C.navy},fontSize:10})),
      [makeCell("Variable Elimination",{color:C.navy,fill:{color:"EFF6FF"},bold:true}),
       makeCell("Exact",{color:C.blue,fill:{color:"EFF6FF"},bold:true}),
       makeCell("MAE = 0",{color:"059669",fill:{color:"EFF6FF"},bold:true}),
       makeCell("~2–4 ms",{color:C.navy,fill:{color:"EFF6FF"}}),
       makeCell("Treewidth",{color:C.navy,fill:{color:"EFF6FF"}}),
       makeCell("General use",{color:C.navy,fill:{color:"EFF6FF"}})],
      [makeCell("Belief Propagation",{color:C.navy,bold:true}),
       makeCell("Exact",{color:C.blue,bold:true}),
       makeCell("MAE = 0",{color:"059669",bold:true}),
       makeCell("~5–8 ms"),
       makeCell("Graph structure"),
       makeCell("Multi-query")],
      [makeCell("Likelihood Weighting",{color:C.navy,fill:{color:"FFFBEB"},bold:true}),
       makeCell("Approx",{color:C.amber,fill:{color:"FFFBEB"},bold:true}),
       makeCell("MAE≈0.004",{color:C.amber,fill:{color:"FFFBEB"}}),
       makeCell("~60 ms",{fill:{color:"FFFBEB"}}),
       makeCell("Sample count",{fill:{color:"FFFBEB"}}),
       makeCell("Large networks",{fill:{color:"FFFBEB"}})],
      [makeCell("Rejection Sampling",{color:C.navy,bold:true}),
       makeCell("Approx",{color:C.red,bold:true}),
       makeCell("MAE≈0.004"),
       makeCell("~2,600 ms",{color:C.red}),
       makeCell("P(ev.) inversely"),
       makeCell("Baseline only",{color:C.red})],
    ];
    sl.addTable(tblData, { x:0.4, y:1.4, w:9.2, h:3.7, colW, rowH:0.62 });

    // Bottom note
    sl.addText(
      "For this 7-node network, exact methods are always preferable. Approximate methods become beneficial at 20–30+ node networks where exact inference is NP-hard.",
      { x:0.4, y:5.22, w:9.2, h:0.32, fontSize:10, color:C.muted, italic:true, align:"center" }
    );
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 11 – Architecture & Codebase
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.navy };

    sl.addText("03  ·  IMPLEMENTATION", {
      x:0.5, y:0.25, w:9, h:0.38,
      fontSize:10, color:C.cyan, bold:true, charSpacing:3, margin:0
    });
    sl.addText("Modular Production-Ready Architecture", {
      x:0.5, y:0.62, w:9, h:0.6,
      fontSize:26, bold:true, color:C.white, fontFace:"Calibri"
    });

    // File tree
    sl.addShape(pres.shapes.RECTANGLE, {
      x:0.4, y:1.38, w:4.6, h:3.85,
      fill:{color:"050810"}, line:{color:C.blue, pt:1}
    });
    sl.addText("Project Structure", {
      x:0.55, y:1.47, w:4.3, h:0.32,
      fontSize:10, color:C.muted, bold:true, margin:0
    });

    const tree = [
      { indent:0, text:"bayesian_inference/",        col:C.cyan,    bold:true },
      { indent:1, text:"src/",                        col:C.offwhite,bold:true },
      { indent:2, text:"network.py",                  col:C.teal,    bold:false },
      { indent:2, text:"inference.py",                col:C.teal,    bold:false },
      { indent:2, text:"benchmark.py",                col:C.teal,    bold:false },
      { indent:1, text:"main.py",                     col:C.amber,   bold:true },
      { indent:1, text:"dataset.py",                  col:C.amber,   bold:true },
      { indent:1, text:"bayesian_engine.py  (CLI)",   col:C.amber,   bold:true },
      { indent:1, text:"outputs/",                    col:C.offwhite,bold:false },
      { indent:2, text:"network_structure.png",       col:C.muted,   bold:false },
      { indent:2, text:"benchmark.png",               col:C.muted,   bold:false },
      { indent:2, text:"convergence.png",             col:C.muted,   bold:false },
    ];
    tree.forEach((line,i) => {
      sl.addText(("  ".repeat(line.indent)) + line.text, {
        x:0.55, y:1.85+i*0.28, w:4.3, h:0.27,
        fontSize:11, color:line.col, bold:line.bold,
        fontFace:"Consolas", margin:0
      });
    });

    // Module cards
    const modules = [
      { icon:iNet,  title:"network.py",   desc:"Defines DAG edges, TabularCPDs, and network validation. Provides plot_network() for visualisation and Markov blanket queries." },
      { icon:iFlask,title:"inference.py", desc:"InferenceEngine class wraps all 4 algorithms behind a unified run_all() API. InferenceResult dataclass holds distributions and timing." },
      { icon:iChart,title:"benchmark.py", desc:"Benchmarker class runs 5 clinical scenarios × 3 trials. Produces speed-vs-accuracy charts and LW convergence study." },
      { icon:iCog,  title:"bayesian_engine.py", desc:"CLI tool for interactive what-if diagnostic queries. Real-time posterior computation for clinical scenario exploration." },
    ];

    modules.forEach((m,i) => {
      const y = 1.38 + i*0.95;
      sl.addShape(pres.shapes.RECTANGLE, {
        x:5.2, y, w:4.4, h:0.85,
        fill:{color:C.navyMid}, line:{color:C.blue, pt:1}
      });
      sl.addImage({ data:m.icon, x:5.3, y:y+0.18, w:0.35, h:0.35 });
      sl.addText(m.title, { x:5.75, y:y+0.08, w:3.7, h:0.32, fontSize:12, bold:true, color:C.cyan, margin:0, fontFace:"Consolas" });
      sl.addText(m.desc,  { x:5.75, y:y+0.4,  w:3.7, h:0.42, fontSize:9.5, color:C.muted, margin:0 });
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 12 – Conclusions
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.navy };

    // Big decorative circle
    sl.addShape(pres.shapes.OVAL, {
      x:6.5, y:-1.2, w:5.5, h:5.5,
      fill:{color:C.blue, transparency:88}, line:{color:C.blue, transparency:88}
    });

    sl.addText("06  ·  CONCLUSIONS", {
      x:0.5, y:0.35, w:9, h:0.38,
      fontSize:10, color:C.cyan, bold:true, charSpacing:3, margin:0
    });
    sl.addText("Key Findings", {
      x:0.5, y:0.72, w:7, h:0.65,
      fontSize:32, bold:true, color:C.white, fontFace:"Calibri"
    });

    const findings = [
      { icon:iCheck, col:C.teal,  text:"Exact inference (VE, BP) achieves perfect accuracy in under 8 ms on this 7-node network — always the right choice at this scale." },
      { icon:iCheck, col:C.teal,  text:"Likelihood Weighting is the best approximate method: 43× faster than Rejection Sampling with identical MAE (~0.004) at 10K samples." },
      { icon:iCheck, col:C.teal,  text:"Convergence follows O(1/√n) — error halves with every 4× increase in samples, matching information-theoretic predictions." },
      { icon:iCheck, col:C.teal,  text:"The network successfully handles all three query types: predictive, diagnostic, and intercausal (explaining away)." },
      { icon:iLight, col:C.amber, text:"Future work: Structure learning from real patient data, continuous variables (Hybrid BN), and larger real-world medical ontologies." },
    ];

    findings.forEach((f,i) => {
      sl.addShape(pres.shapes.RECTANGLE, {
        x:0.4, y:1.55+i*0.8, w:9.1, h:0.7,
        fill:{color:C.navyMid}, line:{color:f.col, pt:1}
      });
      sl.addImage({ data:f.icon, x:0.55, y:1.65+i*0.8, w:0.35, h:0.35 });
      sl.addText(f.text, {
        x:1.05, y:1.6+i*0.8, w:8.3, h:0.6,
        fontSize:12, color: i<4 ? C.offwhite : C.amber, margin:0
      });
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 13 – Thank You
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const sl = pres.addSlide();
    sl.background = { color: C.navy };

    sl.addShape(pres.shapes.OVAL, { x:-1, y:-1, w:5.5, h:5.5,
      fill:{color:C.cyan, transparency:90}, line:{color:C.cyan, transparency:90} });
    sl.addShape(pres.shapes.OVAL, { x:7, y:3, w:4, h:4,
      fill:{color:C.blue, transparency:85}, line:{color:C.blue, transparency:85} });

    sl.addShape(pres.shapes.RECTANGLE, { x:0, y:0, w:0.18, h:5.625, fill:{color:C.cyan} });

    sl.addText("Thank You", {
      x:0.5, y:1.4, w:9, h:1.0,
      fontSize:56, bold:true, color:C.white, fontFace:"Calibri", align:"center"
    });
    sl.addText("Questions Welcome", {
      x:0.5, y:2.5, w:9, h:0.5,
      fontSize:20, color:C.cyan, align:"center", fontFace:"Calibri Light"
    });

    // Team box
    sl.addShape(pres.shapes.RECTANGLE, {
      x:2.0, y:3.25, w:6.0, h:1.6,
      fill:{color:C.navyMid}, line:{color:C.blue, pt:1}
    });
    sl.addText("Team", { x:2.0, y:3.3, w:6.0, h:0.38, fontSize:11, color:C.muted, align:"center", bold:true, charSpacing:2 });
    const members = [
      "Shounak Chatterjee (103)","Sumit Patra (061)",
      "Khairun Khatun (089)","Shristi Pal (069)"
    ];
    members.forEach((m,i) => {
      const x = 2.1 + (i%2)*2.95, y = 3.72 + Math.floor(i/2)*0.48;
      sl.addImage({ data:iCheck, x:x, y:y+0.05, w:0.25, h:0.25 });
      sl.addText(m, { x:x+0.32, y:y, w:2.5, h:0.38, fontSize:12, color:C.offwhite, bold:false, margin:0 });
    });
    sl.addText("Fundamentals of AI & Knowledge Representation", {
      x:0.5, y:5.1, w:9, h:0.3,
      fontSize:10, color:C.muted, italic:true, align:"center"
    });
  }

  // ── Write ──────────────────────────────────────────────────────────────────
  await pres.writeFile({ fileName: "bayesian_network_presentation.pptx" });
  console.log("✓ PPTX written");
})();