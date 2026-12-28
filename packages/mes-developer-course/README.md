# MES Developer Course 1.16.0

Everything a learner's application needs before Lab 1, in one package: MES Core 1.0.12 (Fuuz's MES accelerator: its models, flows, screens and setup records), Line 1's plant data, badge-in employees, the training roles, the Course Data screen with its sample history, and the Machine Control Panel. Install it into a new, empty application. It holds none of the models, flows or screens the labs build.

Install `../dist/MES Developer Course@1.16.0.fuuz` from **Installed Packages** in a new application. See [GETTING-STARTED.md](../../GETTING-STARTED.md).

| Part | Models | Flows | Screens | Records |
| --- | --- | --- | --- | --- |
| MES Core 1.0.12 | 91 | 29 | 64 | 179 |
| MES Developer Course Starter 1.5.0 | 0 | 6 | 9 | 155 |

The course part is the same content as [mes-dev-course-starter](../mes-dev-course-starter/README.md). Built by `python tools/package.py`, which downloads MES Core from Fuuz's public package store; do not edit these files by hand.

## Bundling MES Core: what to know

- **Ownership and license.** MES Core is Fuuz's own accelerator, published by Fuuz as a public package and a public repository (Fuuz-Platform/application-mes-core-accelerator) with no license file. Bundling it unchanged in a Fuuz course is Fuuz redistributing its own work; anyone else forking this repository should check with Fuuz before republishing it.
- **One install, one name.** The application lists one installed package, MES Developer Course. MES Core does not appear as Accelerator Package 1.0.12, so checks that look for that name must look for this one instead.
- **Pinned to Core 1.0.12.** A new MES Core release means rebuilding this package with a new version number. Installing a later MES Core on top of it is an update of records this package created, so test it first in a copy of the application.
- **New applications only.** An application that already has MES Core, or the separate course packages, should not install this package: the same records would come from two packages.
- **Changes to Core.** The only changes to Core's content are routes: its three control panel routes open the course's Machine Control Panel, as `install.py --control-panel` does, and its Production History, Work Unit Device Map and Scrap & Defect mapping routes open the course's Production History, Equipment Devices and Scrap and Defect Codes screens. Core's own screens stay installed, unchanged.
