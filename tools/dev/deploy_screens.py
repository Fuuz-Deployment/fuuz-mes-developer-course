"""Deploy only some course screens to an application, for screen work (not for learners).

  python tools/dev/deploy_screens.py --env-file D:\\dev\\mes-keys.env --key SANDBOX_TOKEN WorkOrderList LineBoard ...

The env file holds NAME=value lines; --key picks the API key to use (FUUZ_API_URL in the file or the environment,
default https://api.build.mfgx.fuuz.app). Each named screen is upserted and a new version deployed, as install.py does.
The control panel copy is left out: install.py --control-panel installs it.
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import install

ap = argparse.ArgumentParser()
ap.add_argument("--env-file", required=True)
ap.add_argument("--key", required=True)
ap.add_argument("screens", nargs="+")
a = ap.parse_args()
env = {}
for line in open(a.env_file, encoding="utf-8-sig"):
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
url = env.get("FUUZ_API_URL") or os.environ.get("FUUZ_API_URL") or "https://api.build.mfgx.fuuz.app"
api = install.Api(url, env[a.key])
wanted = set(a.screens)
orig = install.files
install.files = lambda part, kind: [p for p in orig(part, kind)
                                    if os.path.splitext(os.path.basename(p))[0] in wanted]
for part in ("course", "core-extension", "course-data", "reports"):
    install.install_screens(api, part)
