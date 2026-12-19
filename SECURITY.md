# Security

Please report vulnerabilities privately through GitHub's
[private vulnerability reporting](https://github.com/seandavi/repotools/security/advisories/new),
not in a public issue.

In scope: anything that could make repotools leak a credential (for example a
GitHub token in output, logs or a generated file), change repository settings or
files beyond what a command says it does, or run code from a template or
repository without the user asking for it.

repotools runs with your `gh` credentials, so treat a template from someone else
as code you are about to run.
