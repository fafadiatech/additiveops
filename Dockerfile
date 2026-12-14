# Custom ERPNext image with additiveops app bundled in
# Defaults to ERPNext v16.62.0 (pinned).
ARG FRAPPE_BRANCH=v16.62.0
FROM frappe/erpnext:${FRAPPE_BRANCH}

USER root

# ERPNext v16 ships a MariaDB client (11.x) that defaults to requiring TLS.
# Our mariadb:10.6 dev db has no TLS configured, so `bench new-site` fails with
# "SSL is required, but the server does not support it". Disable the client's
# default TLS requirement for local dev.
RUN printf '[client]\nssl=0\n' > /etc/mysql/conf.d/no-ssl.cnf

# Copy the additiveops app into the bench apps directory
COPY --chown=frappe:frappe apps/additiveops /home/frappe/frappe-bench/apps/additiveops

USER frappe

# Install the app as an editable package so Frappe can discover it
RUN /home/frappe/frappe-bench/env/bin/pip install --no-cache-dir -e /home/frappe/frappe-bench/apps/additiveops

# Make additiveops' public assets (incl. app_logo_url) reachable at
# /assets/additiveops/... in every container started from this image. The
# base image already has a fully-built frappe-bench/assets tree (frappe and
# erpnext CSS/JS bundles) baked in; `sites/assets` is a symlink to it,
# recreated by entrypoint.sh on every container start. additiveops ships no
# CSS/JS of its own yet, only static files, so we skip `bench build`
# entirely (a full rebuild needs a real site config and breaks the Studio
# sub-build) and just add the one symlink bench build would otherwise create
# for a plain asset-only app — identical to the frappe/erpnext symlinks
# already there.
RUN ln -s /home/frappe/frappe-bench/apps/additiveops/additiveops/public \
	/home/frappe/frappe-bench/assets/additiveops
