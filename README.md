# Kubernetes docs assistant

An assistant that answers questions about Kubernetes from the official docs. Every answer carries an exact quote from the docs that supports it.

It covers the four most recent minor versions: 1.38, 1.37, 1.36 and 1.35.

## Status

Just started. Nothing runs yet.

## The docs

The docs are in `data/`, one folder for each version. They come from [kubernetes/website](https://github.com/kubernetes/website), by the Kubernetes Authors, under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license. The files are not changed.

To download them again, run `./scripts/get_docs.sh`.
