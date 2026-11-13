# mdutils-stubs

PEP 561 stubs for [mdutils](https://github.com/didix21/mdutils), a Python
library for generating Markdown files.

## Compatibility

The supported runtime baseline is exactly mdutils 1.8.1. The distribution pins
that runtime version and declares Python >=3.10,<4.0. No compatibility with
other mdutils releases is implied.

The stubs describe the public package surface and preserve package exports and
aliases. See [API coverage](API-COVERAGE.md) for the audit scope and reproducible
checks.

## List items

MDList, MDCheckbox, MdUtils.new_list, and MdUtils.new_checkbox_list accept
string leaves and recursively nested lists. Formatting, link, and image helpers
return strings, so their results can be used as list items. Arbitrary non-string
objects are outside the supported contract.

```python
from mdutils import MdUtils, TextUtils
from mdutils.tools.Image import Image
from mdutils.tools.Link import Inline

items = [
    TextUtils.bold("Important"),
    Inline.new_link("https://example.com", text="docs"),
    Image.new_inline_image("diagram", "diagram.png"),
]
MdUtils("out").new_list(items)
```

Runtime and type-checking fixtures verify these helper-generated list entries.
Nested entries must be actual lists; a tuple or other sequence nested within a
list is not supported. For a separately annotated recursive variable, define a
recursive alias so list invariance does not widen nested values to unsupported
sequences:

```python
from mdutils import MdUtils
from typing import TypeAlias

ListItem: TypeAlias = str | list["ListItem"]
items: list[ListItem] = ["parent", ["child", ["grandchild"]]]
MdUtils("out").new_list(items)
```

## Installation

```shell
python -m pip install mdutils-stubs
```

The stub distribution installs alongside mdutils and is discovered automatically
by MyPy, Pyright, and ty. It is a complete stub-only distribution, so it does not
include a py.typed marker.

## Local CI

See [Development and verification](DEVELOPMENT.md) for the common Alphus
v0.0.3 checker/target setup and commands. Package-specific API inventories,
runtime assertions and packaging checks remain here. The native fixture runner
is retained during parity migration.

## Source policy selection

[quality-gates.toml](quality-gates.toml) retains the optional `stub-package`
source-policy profile. The default `check` profile runs the stub verifier,
native Python lint/format checks, and native Markdown checks; any failing stage
fails that selection. The `stub-package` profile is excluded from the default
selection.

## Maintenance

Review each proposed mdutils version change against its public source and run
the local API, typing, runtime, and packaging checks before widening the
compatibility pin. A dependency update by itself does not establish stub
compatibility.

There is no package publication job. Merging or publishing remains a separate
release decision.

## Attribution and license

These declarations describe the public API of MIT-licensed
[didix21/mdutils](https://github.com/didix21/mdutils). The stub package does not
copy the upstream runtime implementation. See [LICENSE](LICENSE).

### Shared Alphus verification

Alphus is maintainer tooling and is not installed by consumers of `mdutils-stubs`.
Its Git dependency is pinned to `v0.0.3` in `dev`; `dev-experimental` retains the
same pin as a compatibility alias. Target-environment commands and profile
selection are documented in [ALPHUS-VERIFICATION.md](docs/ALPHUS-VERIFICATION.md).

The hosted workflow uses shared gates on Python targets 3.10–3.15, including
installed-wheel consumer checks, positive and expected-negative typing fixtures,
pytest runtime probes, native stubtest, and package builds. The native fixture
runner remains an additional parity lane. Python 3.15 is a compatibility target;
local verification does not establish a hosted matrix run or change support metadata.
