import axios from 'axios'

const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
    headers: {
        'Content-Type': 'application/json',
    },
    timeout: 10000,
})

export async function checkHealth() {
    const { data } = await apiClient.get('/health')
    return data
}

export async function fetchSchema() {
    const { data } = await apiClient.get('/schema')
    return data
}

export async function predictRisk(payload) {
    const { data } = await apiClient.post('/predict', payload)
    return data
}