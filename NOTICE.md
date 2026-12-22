# Third-party material

The GDSII file includes standard cells from the SkyWater SKY130 high-density library. Copyright 2020 The SkyWater PDK Authors. The cells are distributed under the [Apache License, Version 2.0](docs/SKY130-LICENSE.txt). The layout combines these cell instances with new placement, routing and a power network for this design.

The build downloads platform files, KLayout utilities and verification decks from [OpenROAD-flow-scripts](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/ed27c0da399fac7fbd82792449c6ce408c7f553e/flow). Their original licenses apply. The SKY130 DRC deck identifies GPLv3. The source URLs and checksums are recorded in [fetch.py](flow/fetch.py) and [platform.sha256](flow/platform.sha256). The SKY130 HD extraction rule link resolves to the SKY130 HS rule file in that revision.
