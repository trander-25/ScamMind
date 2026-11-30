#!/bin/sh
# Install as /etc/letsencrypt/renewal-hooks/deploy/scammind-reload-nginx.
# Certificate renewal is operational maintenance; it never pulls or deploys source code.
set -eu
nginx -t
systemctl reload nginx
