#!/bin/sh

echo "window.ENV_CONFIG = {" > /frontend/build/env-config.js
echo "  REACT_APP_WS_BASE_URL: \"${REACT_APP_WS_BASE_URL}\"," >> /frontend/build/env-config.js
echo "  REACT_APP_API_BASE_URL: \"${REACT_APP_API_BASE_URL}\"" >> /frontend/build/env-config.js
echo "};" >> /frontend/build/env-config.js

serve -s build -l 3000