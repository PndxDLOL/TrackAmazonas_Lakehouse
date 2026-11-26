from pathlib import Path
import io,tempfile,unittest,json
from scripts.common import dump_json,now_iso
from consolidado.queries import ROOT

def main():
    tmp=ROOT.parent/'temporales_pruebas';tmp.mkdir(exist_ok=True);tempfile.tempdir=str(tmp)
    stream=io.StringIO();suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    text=stream.getvalue();print(text)
    (ROOT/'docs/pruebas_consolidadas.txt').write_text(text,encoding='utf-8')
    dump_json(ROOT/'docs/pruebas_consolidadas.json',dict(created_at=now_iso(),tests_run=result.testsRun,
       passed=result.testsRun-len(result.skipped)-len(result.errors)-len(result.failures),
       skipped=[dict(test=str(t),reason=reason) for t,reason in result.skipped],
       errors=[str(t) for t,_ in result.errors],failures=[str(t) for t,_ in result.failures],
       successful=result.wasSuccessful(),scope='M3 + M4 inicial + consolidación. Mongo se acredita por su evidencia histórica separada; Delta opcional no ejecutado.'))
    return 0 if result.wasSuccessful() else 1
if __name__=='__main__':raise SystemExit(main())
