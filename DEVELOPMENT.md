# Development and verification

Use Python 3.12 for the checker environment and a separate target environment
for each supported Python 3.10–3.15 runtime. Alphus is pinned to Git tag
`v0.0.3` (`997e4641c25339dcf31a510c3122aa50f8309ef1`), not installed as a
runtime dependency of the stub distribution.

## Prepare environments

From the repository root, choose each target interpreter explicitly:

```shell
python3.12 -m venv .venv-checker
python3.10 -m venv .venv-target
.venv-checker/bin/python -m pip install --upgrade pip
.venv-target/bin/python -m pip install --upgrade pip
.venv-checker/bin/python -m pip install --group dev
.venv-target/bin/python -m pip install --group target
.venv-checker/bin/python -m tests.ci quality
.venv-checker/bin/python -m tests.ci target --target-python .venv-target/bin/python
```

On Windows use `py -3.12`, the chosen `py -3.X`, and each environment's
`Scripts/python.exe` instead of `bin/python`. Installations require access to
the configured package registry and the pinned Git repository, or verified
local artifacts. The runner does not download or create environments itself.
Repeat the target preparation and command for every supported interpreter.

## Shared and package-owned checks

`tests.ci` is a thin entry point. Alphus owns isolated build/install, dependency
checks, native MyPy/Pyright/ty fixture execution, native stubtest and configured
API/runtime adapters. The target command then runs this package's pytest suite.
Use `--report /path/to/report.json` to retain the Alphus evidence report. A
failed shared stage stops the command; omitted or unexecuted work is not passed.
Each child receives its selected interpreter's script directory first on PATH,
while other inherited environment settings and the parent environment stay unchanged.

`stub-quality.json` retains package facts: runtime names, fixtures, diagnostic
expectations, API inventory adapter, runtime smoke and reviewed allowlist.
Versioning policy and actual behavioral assertions remain package-owned.
The `quality` profile delegates source and documentation checks to native tools.

The native fixture runner and its configuration-validation tests remain during
parity migration. Native validation is an explicit additional CI lane, not a
claim of complete consolidation. Both the current native diagnostic parser and
Alphus v0.0.3 match fixture basenames rather than exact diagnostic paths; retaining
the native lane does not close that shared limitation. CI explicitly requires
MyPy, Pyright and ty so removing a checker from configuration cannot silently
reduce that lane.

GitHub retains each repository's existing triggers and permissions. Compatibility
jobs select targets explicitly; repository-only quality runs once on Python3.12.
No release or publication is implied by a successful local or CI run.
