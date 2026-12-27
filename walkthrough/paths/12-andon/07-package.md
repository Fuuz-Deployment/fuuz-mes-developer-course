---
title: Package it and install it in QA
minutes: 12
page: packages
deepLink: /system/configuration/packageDefinitions
routeConfirmed: true
check: l12.package
---
## Steps

1. In **Package Definitions**, create a package. On **Package Definition Versions**, create version `1.0.0`, open it and
   press the edit button on **Details** to open the editor.
2. With the buttons above **Hierarchy**, add **DataModel**, **DataFlow** and **Screen**. With **Add New Model**, add
   **Module** and **Sequence**. Select each one and pick your own records in **Records**:

   | Type | Records |
   |---|---|
   | DataModel | `AndonCall` |
   | DataFlow | `Core Ext 01`, `Core Ext 02` |
   | Screen | `AndonBoard`, `AndonCallButton`, `Machine Control Panel - Substitute` |
   | Module | `MES Developer Course Andon` |
   | Sequence | `andonCallNumber` |

3. Save, then press **Run Linter**. It names what your package needs but doesn't hold: `Workunit`, `AndonReason`, the
   module group and the original panel. That is right here: they come with MES Core and the course package. Leave them out,
   and don't use **Fix All (Recursive)**.
4. Choose **Download as .fuuz File**. Install it in your QA environment, which needs MES Core and the course package first.
5. Click **Check my work** and confirm.

## You should see

**Done**, once you confirm the package installed in QA with no errors and holds nothing from Core or `mesDevCourse`.
