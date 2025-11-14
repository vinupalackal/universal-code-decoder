
import os, httpx, json
from typing import Optional, List

def _prompt(code,lang,detail,study,extra):
    return f"Language: {lang}\nDetail: {detail}\nStudy: {study}\nExtra: {extra}\nCode:\n```{lang}\n{code}\n```"

def _ollama_health(url:str)->bool:
    try:
        with httpx.Client(timeout=5.0) as c:
            r=c.get(url+"/api/tags")
            return r.status_code==200
    except Exception:
        return False

def _call_openai(model:str, key:Optional[str], code:str, lang:str, detail:str, study:str, extra:str, temp:float):
    try:
        from openai import OpenAI
    except Exception:
        return {"error":True,"type":"import","message":"OpenAI SDK missing"}
    key=key or os.getenv("OPENAI_API_KEY")
    if not key:
        return {"error":True,"type":"missing_key","message":"No OpenAI key"}
    client=OpenAI(api_key=key)
    try:
        r=client.chat.completions.create(
            model=model,
            messages=[{"role":"user","content":_prompt(code,lang,detail,study,extra)}],
            temperature=temp
        )
        return {"error":False,"content":r.choices[0].message.content}
    except Exception as ex:
        s=str(ex)
        if "429" in s or "insufficient_quota" in s:
            return {"error":True,"type":"quota","message":s}
        return {"error":True,"type":"other","message":s}

def _call_ollama(model:str, url:Optional[str], code:str, lang:str, detail:str, study:str, extra:str, temp:float)->str:
    url=(url or os.getenv("OLLAMA_BASE_URL","http://localhost:11434")).rstrip("/")
    if not _ollama_health(url):
        return "Ollama not running at "+url
    payload={"model":model,"messages":[{"role":"user","content":_prompt(code,lang,detail,study,extra)}],
             "options":{"temperature":temp},"stream":False}
    try:
        with httpx.Client(timeout=120.0) as c:
            r=c.post(url+"/api/chat",json=payload)
            txt=r.text.strip()
            if "\n" in txt:
                last=txt.split("\n")[-1].strip()
            else:
                last=txt
            if "{" in last:
                last=last[last.find("{"):]
            data=json.loads(last)
            return data.get("message",{}).get("content","<empty>")
    except Exception as ex:
        return f"Ollama error: {ex}"

def get_explanation(provider:str, model:str, code:str, language:str, detail:str, study:str,
                    concepts:List[str], extra:str="", temperature:float=0.2,
                    openai_api_key:Optional[str]=None, anthropic_api_key:Optional[str]=None,
                    ollama_base_url:Optional[str]=None)->str:
    if provider=="openai":
        res=_call_openai(model,openai_api_key,code,language,detail,study,extra,temperature)
        if not res.get("error"):
            return res["content"]
        if res.get("type")=="quota":
            return "OpenAI quota exceeded, switching to Ollama\n\n"+_call_ollama(
                os.getenv("OLLAMA_FALLBACK_MODEL","llama3.1"),ollama_base_url,
                code,language,detail,study,extra,temperature)
        return "OpenAI error: "+res.get("message","unknown")
    if provider=="ollama":
        return _call_ollama(model,ollama_base_url,code,language,detail,study,extra,temperature)
    if provider=="mock":
        return "Mock provider: no real LLM call."
    return "Provider not implemented"
