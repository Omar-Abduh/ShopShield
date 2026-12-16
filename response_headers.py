from flask import render_template


def register_headers(app):
    @app.after_request
    def browser_headers(response):
        response.headers.update({
            'Content-Security-Policy': "default-src 'self'; base-uri 'none'; object-src 'none'; "
                                       "frame-ancestors 'none'; form-action 'self'",
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'Referrer-Policy': 'no-referrer',
            'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
            'Cross-Origin-Opener-Policy': 'same-origin',
            'Cross-Origin-Resource-Policy': 'same-origin',
            'Cross-Origin-Embedder-Policy': 'require-corp',
        })
        return response

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(409)
    @app.errorhandler(503)
    def request_error(error):
        return render_template('error.html', error=error), error.code
