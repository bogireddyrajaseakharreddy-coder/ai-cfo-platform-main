// API_URL is read when the app is built.
const api = process.env.API_URL || 'http://127.0.0.1:8000';

export default {
    output: 'standalone',
    async rewrites() {
        return [{ source: '/api/:path*', destination: `${api}/:path*` }];
    },
};
