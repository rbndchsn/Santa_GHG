import sys, os, uno
from com.sun.star.beans import PropertyValue
def pv(n,v):
    p=PropertyValue(); p.Name=n; p.Value=v; return p
local=uno.getComponentContext()
import subprocess, time
port=2003
proc=subprocess.Popen(["soffice","--headless","--invisible","--norestore",f"--accept=socket,host=localhost,port={port};urp;"])
ctx=None
for i in range(60):
    try:
        resolver=local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver",local)
        ctx=resolver.resolve(f"uno:socket,host=localhost,port={port};urp;StarOffice.ComponentContext"); break
    except Exception: time.sleep(1)
smgr=ctx.ServiceManager
desk=smgr.createInstanceWithContext("com.sun.star.frame.Desktop",ctx)
src=uno.systemPathToFileUrl(os.path.abspath(sys.argv[1])); dst=uno.systemPathToFileUrl(os.path.abspath(sys.argv[2]))
doc=desk.loadComponentFromURL(src,"_blank",0,(pv("Hidden",True),))
doc.calculateAll()
doc.storeToURL(dst,(pv("FilterName","Calc Office Open XML"),))
doc.close(True)
try: desk.terminate()
except Exception: pass
proc.wait(timeout=30)
print("ok")
