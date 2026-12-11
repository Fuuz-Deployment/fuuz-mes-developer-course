---
title: Subscribe to the skid
minutes: 8
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
check: l06b.subscription
---
## Steps

1. Check the checkweigher simulator runs: the course start file starts it (`checkweigher-sim`). Run the file again
   if you restarted your computer.
2. On `labMqttBroker`, add one subscription to `vendor/cw01/#` with payload encoding **json**. The event then carries
   the parsed payload in `value.parsedValue`.
3. Restart the gateway.
4. Click **Check my work**.

## You should see

**Passed**: "labMqttBroker subscribes to vendor/cw01/# as json."
