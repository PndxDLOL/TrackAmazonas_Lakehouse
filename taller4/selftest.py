"""Ejecuta la suite M3+M4 y deja evidencia estructurada, incluidos los skips."""
import io,json,sys,unittest,tempfile
from pathlib import Path
from scripts.common import dump_json,now_iso

ROOT=Path(__file__).resolve().parents[1]
def main():
    temp_root=ROOT.parent/'tmp_m4_tests'
    temp_root.mkdir(parents=True,exist_ok=True)
    tempfile.tempdir=str(temp_root.resolve())
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    stream=io.StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    text=stream.getvalue();print(text)
    (ROOT/'docs/pruebas_m3_m4.txt').write_text(text,encoding='utf-8')
    dump_json(ROOT/'docs/pruebas_m3_m4.json',dict(created_at=now_iso(),tests_run=result.testsRun,
        passed=result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped),
        skipped=[{'test':str(t),'reason':reason} for t,reason in result.skipped],
        failures=[str(t) for t,_ in result.failures],errors=[str(t) for t,_ in result.errors],
        successful=result.wasSuccessful(),scope='M3 base + M4 local; no certifica Docker/Mongo ni Delta opcional.'))
    return 0 if result.wasSuccessful() else 1
if __name__=='__main__':raise SystemExit(main())
