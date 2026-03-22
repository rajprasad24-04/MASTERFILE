import { FC } from 'react';
import { Link } from 'react-router-dom';
import { MasterSheetRow } from '@/types';

interface DataTableProps {
  data: MasterSheetRow[];
  isLoading?: boolean;
  hasFilters: boolean;
  totalCount: number;
}

const DataTable: FC<DataTableProps> = ({ data, isLoading, hasFilters, totalCount }) => {
  const formatCurrency = (amount: number | string | null): string => {
    if (amount == null) return '-';
    const num = typeof amount === 'string' ? parseFloat(amount) : amount;
    if (isNaN(num)) return '-';
    return new Intl.NumberFormat('en-IN', {
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(num);
  };

  const getRowClassName = (row: MasterSheetRow): string => {
    if (row.client_status === 'pending') {
      return 'bg-amber-50 border-amber-100';
    }
    return 'bg-white hover:bg-gray-50';
  };

  const getPortfolioCellClassName = (row: MasterSheetRow): string => {
    if (!row.portfolio_updated && row.client_status === 'active') {
      return 'text-gray-400';
    }
    return 'text-gray-900';
  };

  const renderStatusBadge = (status: 'active' | 'pending') => {
    if (status === 'active') {
      return (
        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
          Active
        </span>
      );
    }
    return (
      <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-amber-100 text-amber-800">
        Pending
      </span>
    );
  };

  const renderNameWithBadge = (row: MasterSheetRow) => {
    return (
      <div className="space-y-1">
        <div>{row.name || '-'}</div>
        {row.client_status === 'pending' && (
          <span className="inline-flex items-center px-1.5 py-0.5 rounded text-xs font-medium bg-amber-100 text-amber-800">
            Pending Ops
          </span>
        )}
      </div>
    );
  };

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow border border-gray-200">
        <div className="p-8 text-center">
          <div className="animate-pulse">
            <div className="h-4 bg-gray-200 rounded w-1/4 mx-auto mb-4"></div>
            <div className="space-y-3">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="h-4 bg-gray-100 rounded"></div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow border border-gray-200">
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">
            Master Sheet Data
          </h3>
        </div>

        <div className="mt-3 flex items-center space-x-4 text-xs">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-amber-100 border border-amber-200 rounded"></div>
            <span className="text-gray-600">Pending Ops (not yet processed by operations team)</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-gray-100 border border-gray-200 rounded"></div>
            <span className="text-gray-600">Gray portfolio cells: No portfolio data uploaded yet</span>
          </div>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full">
          <thead>
            <tr className="bg-gray-50 border-b border-gray-200">
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                PAN
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Name
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                App Code
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Mobile
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Email
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                RM
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                AUM
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                Debt
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                Equity
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                Hybrid
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                Liquid
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                Total
              </th>
              <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                Allocation %
              </th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                KYC
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {data.length === 0 ? (
              <tr>
                <td colSpan={15} className="px-4 py-8 text-center text-gray-500">
                  {totalCount === 0 && !hasFilters ? (
                    <div className="space-y-3">
                      <p>No data yet. Upload a file to get started.</p>
                      <Link
                        to="/upload"
                        className="inline-flex items-center px-4 py-2 border border-blue-300 rounded-md text-sm font-medium text-blue-700 bg-blue-50 hover:bg-blue-100 transition-colors"
                      >
                        Upload Data →
                      </Link>
                    </div>
                  ) : (
                    'No records match your filters.'
                  )}
                </td>
              </tr>
            ) : (
              data.map((row, index) => (
                <tr
                  key={`${row.pan}-${index}`}
                  className={`${getRowClassName(row)} border-l-4 transition-colors`}
                >
                  <td className="px-4 py-3 text-sm font-mono text-gray-900">
                    {row.pan || '-'}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-900">
                    {renderNameWithBadge(row)}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-900">
                    {renderStatusBadge(row.client_status)}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-900">
                    {row.app_code || '-'}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-900">
                    {row.mobile || '-'}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-900">
                    {row.email || '-'}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-900">
                    {row.relationship_manager || '-'}
                  </td>
                  <td className={`px-4 py-3 text-sm text-right ${getPortfolioCellClassName(row)}`}>
                    {row.aum ? `₹${formatCurrency(row.aum)}` : '-'}
                  </td>
                  <td className={`px-4 py-3 text-sm text-right ${getPortfolioCellClassName(row)}`}>
                    {row.debt ? `₹${formatCurrency(row.debt)}` : '-'}
                  </td>
                  <td className={`px-4 py-3 text-sm text-right ${getPortfolioCellClassName(row)}`}>
                    {row.equity ? `₹${formatCurrency(row.equity)}` : '-'}
                  </td>
                  <td className={`px-4 py-3 text-sm text-right ${getPortfolioCellClassName(row)}`}>
                    {row.hybrid ? `₹${formatCurrency(row.hybrid)}` : '-'}
                  </td>
                  <td className={`px-4 py-3 text-sm text-right ${getPortfolioCellClassName(row)}`}>
                    {row.liquid_and_ultra_short ? `₹${formatCurrency(row.liquid_and_ultra_short)}` : '-'}
                  </td>
                  <td className={`px-4 py-3 text-sm font-semibold text-right ${getPortfolioCellClassName(row)}`}>
                    {row.total ? `₹${formatCurrency(row.total)}` : '-'}
                  </td>
                  <td className={`px-4 py-3 text-sm text-right ${getPortfolioCellClassName(row)}`}>
                    {row.allocation ? `${parseFloat(String(row.allocation)).toFixed(1)}%` : '-'}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-900">
                    {row.kyc_check || '-'}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default DataTable;