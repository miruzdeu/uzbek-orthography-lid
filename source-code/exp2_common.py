"""Language identifiers used in E2. fastText is called directly on the model file, with no wrapper pre-processing."""
import glob, json, os, subprocess
import data, pycld2, fasttext, fast_langdetect
FTZ = glob.glob(os.path.join(os.path.dirname(fast_langdetect.__file__), "**", "lid.176.ftz"), recursive=True)[0]
_m = fasttext.load_model(FTZ)
def ft(xs): return [_m.predict(x.replace("\n", " "), k=1)[0][0].replace("__label__", "") for x in xs]
def _c2(x):
    try: return pycld2.detect(x)[2][0][1]
    except Exception: return "err"
def c2(xs): return [_c2(x) for x in xs]
def cld3(xs):
    js = ("const {loadModule}=require('cld3-asm');const L=require('fs').readFileSync(0,'utf8');"
          "loadModule().then(f=>{const c=f.create(0,2000);console.log(JSON.stringify(JSON.parse(L).map(t=>c.findLanguage(t).language)))})")
    r = subprocess.run(["node", "-e", js], input=json.dumps(xs), capture_output=True, text=True, cwd=f"{data.RAW}/node")
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return json.loads(r.stdout.strip().splitlines()[-1])
DET = {"fastText lid.176.ftz": ft, "CLD2": c2, "CLD3": cld3}
