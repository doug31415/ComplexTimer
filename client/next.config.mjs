/** @type {import('next').NextConfig} */
const nextConfig = {
    output: "standalone", // used by the production image below
    async rewrites() {
        return [
            {
                source: "/api/:path*",
                // "server" is the compose service name, resolved inside the container
                destination: `${process.env.API_TARGET ?? "http://server:5000"}/api/:path*`,
            },
        ];
    },
};

export default nextConfig;