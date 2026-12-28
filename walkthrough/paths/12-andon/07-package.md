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
   **Module**, **Sequence** and **NotificationChannel**. Select each one and pick your own records in **Records**:

   | Type | Records |
   |---|---|
   | DataModel | `AndonCall` |
   | DataFlow | `Core Ext 01`, `Core Ext 02` |
   | Screen | `AndonBoard`, `AndonCallButton`, `Machine Control Panel - Substitute` |
   | Module | `MES Developer Course Andon` |
   | Sequence | `andonCallNumber` |
   | NotificationChannel | `Andon Calls` |

   Leave the channel's recipients out: each environment has its own.

3. Select **Module** and set **Insert Before** to **DataModel**. Do the same for **Sequence**. The model belongs to the
   module and uses the sequence, so both must be installed before it.
4. Save, then press **Run Linter**. It names what your package needs but doesn't hold: `Workunit`, `AndonReason`, the
   module group and the original panel. That is right here: they come with MES Core and the course package. Leave them out,
   and don't use **Fix All (Recursive)**.
5. Choose **Download as .fuuz File**. Install it in your QA environment, which needs MES Core and the course package first.
6. Click **Check my work** and confirm.

## You should see

**Done**, once you confirm the package installed in QA with no errors and holds nothing from Core or `mesDevCourse`.
