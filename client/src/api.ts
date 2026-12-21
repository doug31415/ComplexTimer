// Shape of the Flask response from GET /api/hello
export interface HelloResponse {
    message: string;
}

export async function fetchHello(): Promise<HelloResponse> {
    const res = await fetch("/api/hello");
    if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
    }
    return (await res.json()) as HelloResponse;
}