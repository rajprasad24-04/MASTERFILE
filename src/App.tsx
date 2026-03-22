import { FC } from 'react';
import { Routes, Route, Navigate, Link, useLocation } from 'react-router-dom';
import UploadPage from '@/pages/UploadPage';
import MasterSheetPage from '@/pages/MasterSheetPage';

const App: FC = () => {
  const location = useLocation();

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white border-b border-gray-200 shadow-sm">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex h-16 items-center justify-between">
            <div className="flex items-center">
              <h1 className="text-xl font-semibold text-gray-900">Master Sheet</h1>
            </div>
            <div className="flex space-x-8">
              <Link
                to="/upload"
                className={`inline-flex items-center px-3 py-2 text-sm font-medium ${
                  location.pathname === '/upload'
                    ? 'border-b-2 border-blue-500 text-blue-600'
                    : 'text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Upload
              </Link>
              <Link
                to="/master-sheet"
                className={`inline-flex items-center px-3 py-2 text-sm font-medium ${
                  location.pathname === '/master-sheet'
                    ? 'border-b-2 border-blue-500 text-blue-600'
                    : 'text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Master Sheet
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <main>
        <Routes>
          <Route path="/" element={<Navigate to="/upload" replace />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/master-sheet" element={<MasterSheetPage />} />
        </Routes>
      </main>
    </div>
  );
};

export default App;