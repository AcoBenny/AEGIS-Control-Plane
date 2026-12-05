# Portable edge and hosted-platform methods

Advisory only. Uses approved local or supplied redacted observations. No remote deployment, hosted tools, account access, tokens or platform commands.

## aoa/binding-mode-proof

Inventory only the bindings needed by the first meaningful request. Label each binding as local fixture, emulator, or separately authorized remote target and record the actual resolved resource identity without credentials. A successful process start proves neither the intended binding nor request behavior. Use approved local fixtures and verify a meaningful request and response under that exact mode; keep remote behavior unverified.

Output: Binding and mode receipt, scoped request outcome, and remaining target gaps.

## aoa/route-precedence-receipt

List overlapping routes and their source, effective order, normalization, static-file behavior and fallback before claiming which handler wins. Use benign local requests to show first match versus actual handling, including one expected overlap and one non-match control. Mark unexercised hosting rules unknown rather than assuming development order matches deployed order.

Output: Local input-to-handler table and tested precedence with host-dependent limits.

## aoa/shared-cache-eligibility

Separate cache policy intent, response eligibility, representation key and actual observations. Treat personalized or private fixtures as ineligible for shared reuse; compare two benign fixture variants and a negative control without real private data. A local emulator that ignores cache directives is not proof of shared behavior. Record purge or invalidation assumptions and keep absent deployed evidence unverified.

Output: Cache eligibility matrix, tested variants and explicit non-claims about deployed caching.

## aoa/async-process-contract

Distinguish acceptance, process started, completed result and observation stopped. A timed-out or cancelled observer does not prove process exit; account for whether work is still running or unknown before proposing a retry. Pin the caller and runner protocol pair if it changes, and use harmless local fixtures to verify one accepted start, one terminal receipt and one wait-only cancellation.

Output: Version-bound lifecycle table, process versus wait evidence and unresolved-effect hold.
