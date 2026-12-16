# Security

[← Back to the README](../../README.en.md) · [Castellano](../../SECURITY.md) · [Valencià](../va/security.md) · **English**

## Reporting a problem

**Don't open a public issue.** Use GitHub's private reporting: the **Security → [Report a vulnerability](https://github.com/AIAYN-creator/E1vsE2/security/advisories/new)** tab of this repository.

Say what you found, how to reproduce it and what impact you think it has. I'll try to answer within a week. This is a personal project with no team behind it, so please be patient.

## In scope

- Code in this repository that could run something unintended, leak data or take the service down.
- Ways to make the tool give a false answer on purpose (for instance, by tampering with what it reads from the panel).
- On the [web](https://e1vse2.vercel.app) and the QR codes: any way of redirecting people to another page.

## Out of scope

- Failures or outages of Metrovalencia's website: that's FGV's business.
- Data arriving late or being inaccurate: that's an ordinary bug, open an issue.

## A warning about QR codes

The only official QR code for this project will be the one linked from this repository. If you see an E1vsE2 QR code in a station that leads to another address, don't use it and let us know.

## Supported versions

Only the latest version of the `main` branch.
