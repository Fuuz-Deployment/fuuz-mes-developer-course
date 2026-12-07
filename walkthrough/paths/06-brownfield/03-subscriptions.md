---
title: Subscribe to the tags M3 has
minutes: 10
page: devices
deepLink: /system/internetOfThings/devices/simsLogixL83e?component=DeviceSubscriptionNestedTable
routeConfirmed: true
check: l06.subscriptions
---
The package gave `simsLogixL83e` six subscriptions. The mapper needs three more.

## Steps

1. Click **Open Device Subscriptions**.
2. Add `Line_RejectCount`, `Line_FaultCode` and `HMI_Mode`. End each id with the tag name, as the package's own do:
   the mapper reads the tag from the end of the event's topic.
3. Restart the gateway.
4. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Subscriptions on `simsLogixL83e` | Ids end in | `Line_RejectCount`, `Line_FaultCode`, `HMI_Mode` |

## You should see

**Passed**: "simsLogixL83e has the nine subscriptions the mapper reads."

## If it does not work

- **The whole device stops reading**: the EtherNet/IP driver stops the scan when one tag fails. Do not subscribe to
  the `Alarm` BOOL array; read `AlarmCode` instead.
