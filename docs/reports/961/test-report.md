# Test report: issue #961 (save point, not a completion)

No test was run at this save.

The staged change holds no test file and touches no existing test. The issue names four checks, none of them run here:

- T1: a request to /privacy.html on the new domain returns 200.
- T2: a request to /demos gives a Location header on the new domain.
- T3: a POST request returns 405.
- T4: `npx eslint workers/aletheia-site/worker.js` is clean.

Still to do before landing: run the suite and record its result here.
