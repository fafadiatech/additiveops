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
