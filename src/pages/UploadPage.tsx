import { FC } from 'react';
import FileUploadCard from '@/components/FileUploadCard';
import { ImportResult } from '@/types';

const UploadPage: FC = () => {
  const handleUploadSuccess = (endpoint: string) => (result: ImportResult) => {
    console.log(`${endpoint} upload completed:`, result);
  };

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          Data Upload Center
        </h2>
        <p className="text-gray-600">
          Upload your Excel files to import data into the master sheet system.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <FileUploadCard
          title="Onboarding Data"
          description="Upload new client details. Clients here will show as 'Pending' until processed."
          endpoint="onboarding"
          onUploadSuccess={handleUploadSuccess('onboarding')}
        />

        <FileUploadCard
          title="Client List"
          description="Upload full client profile data. This is the source of truth for all clients."
          endpoint="client-list"
          onUploadSuccess={handleUploadSuccess('client-list')}
        />

        <FileUploadCard
          title="Portfolio Data"
          description="Upload daily AUM and portfolio allocation data."
          endpoint="portfolio"
          onUploadSuccess={handleUploadSuccess('portfolio')}
        />
      </div>

      <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h3 className="text-sm font-medium text-blue-800 mb-2">
          Upload Guidelines
        </h3>
        <ul className="text-xs text-blue-700 space-y-1">
          <li>• Only Excel (.xlsx) files are supported</li>
          <li>• Files should follow the expected column structure for each data type</li>
          <li>• Duplicate records will be updated based on matching criteria</li>
          <li>• Any errors during processing will be displayed in the upload results</li>
          <li>• Check the Master Sheet page to view the imported data</li>
        </ul>
      </div>
    </div>
  );
};

export default UploadPage;