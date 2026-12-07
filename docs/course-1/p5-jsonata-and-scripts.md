# P5. JSONata and Scripts in Fuuz

**About 60 minutes · Self-paced · Hands-on in your application**

## Start here

A query returns ten stop records, and the supervisor wants one number: total minutes lost. Somewhere between the data and the screen, something has to add them up. In Fuuz that something is usually one line of JSONata.

## What you'll be able to do

- Write JSONata that shapes, filters and sums MES data.
- Explain what `$`, `$$` and `$state` mean in a screen and in a data flow.
- Decide when a JavaScript Script node is the better tool, and why Edge flows stay in JSONata.

## 1. Where expressions run

| Where | Language | Typical job |
| --- | --- | --- |
| Screen element properties and actions | JSONata | Show a value, hide a button, react to a change |
| Validation rules | JSONata | Return true when the input is valid |
| Data flow Transform and condition nodes | JSONata | Shape a payload, decide a branch |
| Set Context and Merge Context nodes | JSONata | Keep values for later nodes |
| Script nodes and saved scripts | JavaScript | Loops, multi-step logic, error handling |

JSONata is the default. Reach for JavaScript when the logic needs steps, loops or try and catch that would make a JSONata expression hard to read. Script nodes run in your application's backend flows (Document, System, Integration and Screen). Edge flows run on the gateway, so everything there, from tag mapping to counter logic, is written in JSONata.

## 2. The context you're in

The same `$` means different things in different places.

| Symbol | In a data flow | In a screen |
| --- | --- | --- |
| `$` | The payload arriving at this node | The data of the element you're in, such as a form's values or a table row |
| `$$` | The root of the input | The root of the input |
| `$state.context` | Values kept earlier in the flow with Set or Merge Context | Not available |
| `$metadata.user` | Not available: the screen passes `$metadata.user.id` in the flow's request | The signed-in user, such as `$metadata.user.id` |
| `$components` | Not available | Other elements on the screen, by name |

> **From your world.** `$state.context` plays the role of a script's local variables carried across nodes. `$components` is how a Perspective binding would reach another component on the view.

## 3. Five expressions you'll use in every session

Work through these in the JSONata exerciser or a Transform node, with the P4 query result as input.

```jsonata
/* 1. Pull the records out of the edges */
practiceStop.edges.node

/* 2. Total minutes lost */
$sum(practiceStop.edges.node.durationMinutes)

/* 3. Only long stops, as a smaller shape */
practiceStop.edges.node[durationMinutes > 10].{ "when": startTime, "minutes": durationMinutes, "why": reason }

/* 4. Minutes per reason */
practiceStop.edges.node{ reason: $sum(durationMinutes) }

/* 5. A safe default */
$count(practiceStop.edges.node) > 0 ? "Stops recorded" : "No stops"
```

Four habits keep JSONata out of trouble:

- Join strings with `&`, not `+`.
- Compare with `=`, not `==`.
- There's no `!`. Use `$not(...)`.
- A missing field returns nothing rather than an error, so check with `$exists(...)` when it matters.

## 4. Multi-step logic in JSONata and JavaScript

The Lab 5 signal handler turns a raw PLC counter into a delta while handling rollovers and resets. It runs on the Edge Gateway, so it's JSONata. A block in parentheses holds several steps, `:=` binds a variable, and a function keeps the rule in one place:

```jsonata
(
  $WRAP := 2147483648;
  $delta := function($last, $count) {(
    $not($exists($last)) ? 0 :                           /* first value: baseline only */
    $count >= $last ? $count - $last :                    /* normal: the counter went up */
    $last > $WRAP * 0.9 ? $count + $WRAP - $last :        /* rollover near the top of the range */
    $count                                                /* reset to zero: count from zero */
  )};
  { "delta": $delta(lastCount, count), "lastCount": count }
)
```

In a backend flow, the same rule fits a JavaScript Script node, which is easier to extend once it grows loops or error handling:

```javascript
const last = $.lastCount ?? $.count;
const WRAP = 2 ** 31;
const delta = $.count >= last
  ? $.count - last                  // normal: the counter went up
  : last > WRAP * 0.9
    ? $.count + WRAP - last         // rollover near the top of the range
    : $.count;                      // reset to zero: count from zero
return { delta, lastCount: $.count };
```

## Try it

1. Write an expression that returns the longest stop's reason.
2. Write a validation expression for a form field `durationMinutes` that must be between 0 and 480.
3. Rewrite expression 4 so the result is an array of `{ "reason", "minutes" }` objects, sorted by minutes, largest first.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- JSONata is the default everywhere and the language of Edge flows; JavaScript Script nodes are for multi-step logic in backend flows.
- `$` depends on where you are. In flows, keep values in `$state.context`.
- Remember `&`, `=`, `$not()` and missing-field behavior.

**Go deeper:** the **Fuuz JSONata Scripting** course in this LMS.
