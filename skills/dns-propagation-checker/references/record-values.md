# How to write expected values

A DNS server matches when its set of answers equals `expectedValues`. Order does not matter and surrounding spaces are ignored. Everything else is exact, including letter case. List every value of the record set, not only the new one. Names have no trailing dot.

| Type | Form of one value | Example |
|---|---|---|
| `A` | IPv4 address | `203.0.113.10` |
| `AAAA` | compressed lowercase IPv6 address | `2001:db8::10` |
| `CNAME`, `NS`, `PTR` | host name | `target.example.net` |
| `MX` | priority, host | `10 mail.example.com` |
| `TXT` | full text of one record, split strings joined, no quotes | `v=spf1 include:_spf.example.com -all` |
| `CAA` | flags, tag, value | `0 issue letsencrypt.org` |
| `SRV` | priority, weight, port, target | `10 5 5060 sip.example.com` |
| `DS` | key tag, algorithm, digest type, uppercase hex digest | `12345 13 2 A1B2C3` |
| `TLSA` | usage, selector, matching type, uppercase hex data | `3 1 1 A1B2C3` |
| `DNSKEY` | flags, protocol, algorithm, Base64 key | `257 3 13 <key>` |

For `SOA`, `NAPTR`, `HTTPS`, and `SVCB`, the exact text is hard to write by hand. Run once without expected values, then copy the value from `answers`. An `SOA` value is JSON text.
