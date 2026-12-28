FROM nginxinc/nginx-unprivileged:alpine

WORKDIR /usr/share/nginx/html

COPY --chown=nginx:nginx index.html .
COPY --chown=nginx:nginx script.js .
COPY --chown=nginx:nginx style.css .

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
