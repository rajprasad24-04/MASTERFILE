import { FC, useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { apiClient } from '@/api/client';
import DataTable from '@/components/DataTable';
import Pagination from '@/components/Pagination';

const MasterSheetPage: FC = () => {
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(50);
  const [searchTerm, setSearchTerm] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('');

  // Debounced search effect
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchTerm);
      setCurrentPage(1);
    }, 300);
    return () => clearTimeout(timer);
  }, [searchTerm]);

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['masterSheet', currentPage, pageSize, debouncedSearch, statusFilter],
    queryFn: () => apiClient.fetchMasterSheet(
      currentPage,
      pageSize,
      debouncedSearch || undefined,
      statusFilter || undefined
    ),
  });

  const handlePageChange = (newPage: number) => {
    setCurrentPage(newPage);
  };

  const handlePageSizeChange = (newPageSize: number) => {
    setPageSize(newPageSize);
    setCurrentPage(1);
  };

  const handleRefresh = () => {
    refetch();
  };

  const handleStatusFilterChange = (value: string) => {
    setStatusFilter(value);
    setCurrentPage(1);
  };

  const hasFilters = !!(debouncedSearch || statusFilter);

  return (
    <div className="mx-auto max-w-full px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">
              Master Sheet
            </h2>
            <p className="text-gray-600">
              Consolidated view of all client data. Client list is the source of truth, merged with portfolio data.
            </p>
          </div>
          <button
            onClick={handleRefresh}
            disabled={isLoading}
            className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 disabled:bg-gray-100 disabled:cursor-not-allowed"
          >
            <svg
              className="h-4 w-4 mr-2"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
              />
            </svg>
            Refresh
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-6 bg-red-50 border border-red-200 rounded-md p-4">
          <div className="text-sm font-medium text-red-800 mb-1">
            Error Loading Data
          </div>
          <div className="text-sm text-red-600">
            {error instanceof Error ? error.message : 'An unexpected error occurred'}
          </div>
          <button
            onClick={handleRefresh}
            className="mt-2 text-sm text-red-600 hover:text-red-500 font-medium"
          >
            Try Again
          </button>
        </div>
      )}

      {/* Filter Bar */}
      <div className="mb-6 bg-white rounded-lg shadow border border-gray-200 p-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:space-x-4 space-y-3 sm:space-y-0">
          <div className="flex-1">
            <div className="relative">
              <input
                type="text"
                placeholder="Search by PAN or name..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
              <svg
                className="absolute right-3 top-2.5 h-4 w-4 text-gray-400"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                />
              </svg>
            </div>
          </div>
          <div className="sm:w-48">
            <select
              value={statusFilter}
              onChange={(e) => handleStatusFilterChange(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">All</option>
              <option value="active">Active</option>
              <option value="pending">Pending</option>
            </select>
          </div>
        </div>
      </div>

      <div className="space-y-0">
        <DataTable
          data={data?.items || []}
          isLoading={isLoading}
          hasFilters={hasFilters}
          totalCount={data?.total_count || 0}
        />

        {data && !isLoading && (
          <Pagination
            currentPage={data.page}
            totalPages={data.total_pages}
            pageSize={data.page_size}
            totalCount={data.total_count}
            onPageChange={handlePageChange}
            onPageSizeChange={handlePageSizeChange}
            isLoading={isLoading}
          />
        )}
      </div>

      {data && data.total_count > 0 && (
        <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-white rounded-lg border border-gray-200 p-4">
            <div className="text-sm text-gray-500">Total Records</div>
            <div className="text-2xl font-semibold text-gray-900">
              {data.total_count.toLocaleString()}
            </div>
          </div>

          <div className="bg-amber-50 rounded-lg border border-amber-200 p-4">
            <div className="text-sm text-amber-700">Pending Ops</div>
            <div className="text-2xl font-semibold text-amber-900">
              {data.items.filter(item => item.client_status === 'pending').length}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MasterSheetPage;