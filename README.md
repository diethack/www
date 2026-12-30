# Diethack Homepage

Build the [site files](https://github.com/diethack/diethack.github.io)
and compute the example diets with
[diethack](https://github.com/diethack/diethack) 1.0.0.

## Local build

Use Docker with BuildKit for Linux on x86-64. Run these commands from
the repository root.

```sh
docker build --platform linux/amd64 -t diethack-www:local .
docker run --network none --name diethack-preview \
    diethack-www:local bash -ec '
    install -d -o user -g user /var/tmp/diethack-www
    sudo -iu user /diethack-www/run/makewww.sh
'
docker cp diethack-preview:/var/tmp/diethack-www/. ./preview/
docker rm diethack-preview
```

The Arch build runs offline after downloading the pinned inputs. Keep
the nesting in `diethack-www/setup/npm.lock`
when editing dependencies.

## Publishing

The original `run.sh` uses `diethack/diethack-www:2` and
force-pushes the generated site. Keep deployment keys out of the build
context.

Store the publishing configuration in `/etc/diethack-www/config.sh`.

```
URL='<<<www.diethack.org>>>'
GIT_REPO='<<<git@github.com:diethack/diethack.github.io.git>>>'
GIT_USER='<<<James T. Kirk>>>'
GIT_EMAIL='<<<kirk@enterprise.uss>>>'
ID_RSA_PUB='<<<public ssh rsa key to access to the git repo>>>'
ID_RSA='<<<private ssh rsa key to access to the git repo>>>'
```

## License

The contents of this repo is licensed under MIT License.

## Contact

Oleg Plakhotniuk: contact@diethack.org
