---
title: Fill in the tag template by hand
minutes: 8
check: l05.template
---
Before you touch the gateway, write down what M2 must expose to meet the standard. This is the conversation you will
have with a machine builder.

## Steps

1. Open `standard/tag-template.csv` in the course repo.
2. Fill in five rows for M2: its state, mode, good count, reject count and fault code. For each, write the standard
   path (`demo/plant1/line1/m2/...`), the OPC UA node id, the data type and the rule from the standard.
3. Click **Check my work** and confirm.

## You should see

**Done**, once you confirm. Compare your rows with the standard's G3 to G5 sections. Which rule would your machine
builders push back on?
