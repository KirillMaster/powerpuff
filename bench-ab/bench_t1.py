import sys
sys.path.insert(0,'D:/Pet/powerpuff/scripts')
import forge_run
def stop(self):
    self.state["bench_stop"]=True
    self.save()
    print("BENCH: turn1 done", flush=True)
    raise SystemExit(0)
forge_run.Run.plain_build=stop
sys.exit(forge_run.main())
