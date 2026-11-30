const API_BASE_URL = ""; // بعد نشر الخادم: ضع رابطه هنا، مثال https://your-api.example.com
const $ = id => document.getElementById(id);
let lang = "ar";
const translations = {
 ar:{btn:"العربية",welcome:"أهلاً بيك في ذاكرلي 👋",intro:"ارفع محاضرتك وخلي الذكاء الاصطناعي يساعدك تفهمها، تلخصها، وتراجعها.",start:"ابدأ مذاكرتك",upload:"ارفع ملف المحاضرة",hint:"PDF أو PowerPoint أو Word أو صور",choose:"اختار الملفات",language:"لغة الشرح",analyze:"✨ اشرح ولخّص المحاضرة",features:"مميزات ذاكرلي",status:"ارفع ملفًا للبدء.",empty:"اختار ملف محاضرة الأول.",working:"جاري تحليل المحاضرة... قد يستغرق ذلك بعض الوقت.",error:"حصل خطأ: ",f1:"شرح المحاضرة",d1:"شرح مبسط خطوة بخطوة",f2:"تلخيص ذكي",d2:"أهم الأفكار والتعريفات",f3:"اختبرني",d3:"أسئلة اختيار من متعدد",f4:"كروت المراجعة",d4:"Flashcards للحفظ"},
 en:{btn:"English",welcome:"Welcome to Zakerly 👋",intro:"Upload your lecture and let AI help you understand, summarize, and review it.",start:"Start studying",upload:"Upload your lecture",hint:"PDF, PowerPoint, Word, or images",choose:"Choose files",language:"Explanation language",analyze:"✨ Explain and summarize",features:"Zakerly features",status:"Upload a file to begin.",empty:"Choose a lecture file first.",working:"Analyzing your lecture... this may take a moment.",error:"Something went wrong: ",f1:"Lecture explanation",d1:"Clear step-by-step explanation",f2:"Smart summary",d2:"Key ideas and definitions",f3:"Quiz me",d3:"Multiple-choice questions",f4:"Flashcards",d4:"Cards for revision"}
};
function applyLanguage(){
 const t=translations[lang]; document.documentElement.lang=lang;document.documentElement.dir=lang==="ar"?"rtl":"ltr";
 $("langBtn").textContent=t.btn;$("welcome").textContent=t.welcome;$("intro").textContent=t.intro;$("startTitle").textContent=t.start;
 $("uploadTitle").textContent=t.upload;$("uploadHint").textContent=t.hint;$("chooseBtn").textContent=t.choose;
 $("languageLabel").textContent=t.language;$("analyzeBtn").textContent=t.analyze;$("featuresTitle").textContent=t.features;
 ["f1","d1","f2","d2","f3","d3","f4","d4"].forEach(id=>$(id).textContent=t[id]);
}
$("langBtn").onclick=()=>{lang=lang==="ar"?"en":"ar";applyLanguage();};
$("chooseBtn").onclick=()=>$("files").click();
$("files").onchange=()=>{$("fileNames").textContent=[...$("files").files].map(f=>"• "+f.name).join("\n");};
$("analyzeBtn").onclick=async()=>{
 const files=[...$("files").files];if(!files.length){$("status").textContent=translations[lang].empty;return;}
 if(!API_BASE_URL){$("status").textContent="الواجهة جاهزة، لكن لازم ننشر خادم AI ونضع رابطه في app.js لتفعيل التحليل الفعلي.";return;}
 const data=new FormData();files.forEach(f=>data.append("files",f));data.append("language",$("language").value);
 $("analyzeBtn").disabled=true;$("status").textContent=translations[lang].working;$("result").classList.add("hidden");
 try{
  const response=await fetch(API_BASE_URL+"/api/study",{method:"POST",body:data});
  const payload=await response.json();if(!response.ok)throw new Error(payload.detail||"Request failed");
  $("result").textContent=payload.study_text||"No explanation returned";$("result").classList.remove("hidden");$("status").textContent="تم تجهيز شرح المحاضرة.";
 }catch(e){$("status").textContent=translations[lang].error+e.message;}
 finally{$("analyzeBtn").disabled=false;}
};
if("serviceWorker" in navigator){window.addEventListener("load",()=>navigator.serviceWorker.register("./sw.js").catch(()=>{}));}
applyLanguage();
