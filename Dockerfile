FROM mcr.microsoft.com/azurelinux/base/python:3.12 AS backend

RUN tdnf distro-sync -y && \
    tdnf install -y ca-certificates && \
    tdnf clean all

WORKDIR /app

COPY backend /app

RUN pip install -r /app/requirements.txt

EXPOSE 8080

ENTRYPOINT [ "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080", "--proxy-headers"]

FROM mcr.microsoft.com/azurelinux/base/nodejs:20 AS web-builder

RUN tdnf distro-sync -y && \
    tdnf install -y jq git


FROM mcr.microsoft.com/azurelinux/base/nodejs:20 AS web

RUN tdnf distro-sync -y && \
    tdnf install -y jq && \
    tdnf clean all

WORKDIR /frontend
COPY frontend/package*.json ./
COPY frontend/ .
RUN npm install
RUN npm run build

# Copy config template
COPY frontend/env-config.js /frontend/env-config.template.js
COPY frontend/startup.sh /frontend/startup.sh
RUN chmod +x /frontend/startup.sh

# Install a lightweight production server
RUN npm install -g serve

# Replace this with your application's default port
EXPOSE 3000

# Use the startup script instead of directly running serve
ENTRYPOINT ["/frontend/startup.sh"]