import { ImportResult, PaginatedMasterSheet } from '@/types';

const BASE_URL = 'http://localhost:8000/api/v1';

export const apiClient = {
  async uploadFile(endpoint: string, file: File): Promise<ImportResult> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${BASE_URL}/upload/${endpoint}`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const detail = await response.text();
      throw new Error(detail || `Upload failed: ${response.statusText}`);
    }

    return response.json();
  },

  async fetchMasterSheet(
    page: number,
    pageSize: number,
    search?: string,
    status?: string,
  ): Promise<PaginatedMasterSheet> {
    const params = new URLSearchParams({
      page: String(page),
      page_size: String(pageSize),
    });
    if (search) params.append('search', search);
    if (status) params.append('status', status);

    const response = await fetch(`${BASE_URL}/mastersheet?${params}`);

    if (!response.ok) {
      throw new Error(`Failed to fetch master sheet: ${response.statusText}`);
    }

    return response.json();
  },
};