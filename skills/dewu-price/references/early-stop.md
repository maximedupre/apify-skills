# Handle a run that stopped early

The saved rows are valid and already billed. Use them, and run only the rest.

1. Find the reason:
   - Spending limit line in the log: tell the user. A new run needs a higher limit or more credit, so wait for the user to fix it.
   - `TIMED-OUT`: use a higher `timeout` value in the next run.
   - `FAILED`: read `statusMessage`. If it asks to run again later, wait before the next run.
   - `ABORTED`: someone stopped the run. Ask the user before you start another.
2. List the entries to run again: those that were not checked and those that could not be loaded. Leave out every entry that is accounted for, because its products would be billed again.
3. A keyword with some rows can also be unfinished. Report its rows as a partial result. Searching it again bills its saved products again, so ask the user first.
4. Keep the files of the stopped run, because the next run replaces them:

   ```bash
   cp input.json stopped-input.json
   cp items.json stopped-items.json
   cp run.log stopped-run.log
   ```

5. Write only the remaining entries to `input.json` and follow "Run the Actor" in `SKILL.md` again. If that run also stops early, do step 6 first, then start again at step 1.
6. Merge the rows and restore the full input, then continue with the use case:

   ```bash
   jq -s 'add | unique_by(.productId)' stopped-items.json items.json > all-items.json
   mv all-items.json items.json
   mv stopped-input.json input.json
   ```

   Judge each entry by the log of the last run that included it. If the stopped run did not end as `SUCCEEDED`, the missing details in its rows stay "missing or could not be loaded".
