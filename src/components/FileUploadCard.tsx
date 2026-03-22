import { FC, useState, useRef } from 'react';
import { useMutation } from '@tanstack/react-query';
import { apiClient } from '@/api/client';
import { ImportResult } from '@/types';

interface FileUploadCardProps {
  title: string;
  description: string;
  endpoint: string;
  onUploadSuccess?: (result: ImportResult) => void;
}

const FileUploadCard: FC<FileUploadCardProps> = ({
  title,
  description,
  endpoint,
  onUploadSuccess
}) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const uploadMutation = useMutation({
    mutationFn: (file: File) => apiClient.uploadFile(endpoint, file),
    onSuccess: (result) => {
      onUploadSuccess?.(result);
    },
  });

  const handleFileSelect = (file: File) => {
    if (file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet') {
      setSelectedFile(file);
      uploadMutation.reset();
    } else {
      alert('Please select an Excel (.xlsx) file');
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      handleFileSelect(files[0]);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      handleFileSelect(files[0]);
    }
  };

  const handleUpload = () => {
    if (selectedFile) {
      uploadMutation.mutate(selectedFile);
    }
  };

  const handleReset = () => {
    setSelectedFile(null);
    uploadMutation.reset();
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">{title}</h3>
        <p className="text-sm text-gray-600">{description}</p>
      </div>

      <div
        className={`border-2 border-dashed rounded-lg p-6 text-center transition-colors ${
          isDragOver
            ? 'border-blue-400 bg-blue-50'
            : 'border-gray-300 hover:border-gray-400'
        }`}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".xlsx"
          onChange={handleFileInputChange}
          className="hidden"
        />

        {selectedFile ? (
          <div className="space-y-2">
            <div className="text-sm font-medium text-gray-900">
              Selected: {selectedFile.name}
            </div>
            <div className="text-xs text-gray-500">
              Size: {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
            </div>
          </div>
        ) : (
          <div className="space-y-2">
            <svg
              className="mx-auto h-12 w-12 text-gray-400"
              stroke="currentColor"
              fill="none"
              viewBox="0 0 48 48"
            >
              <path
                d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                strokeWidth={2}
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <div className="text-sm text-gray-600">
              Drop your Excel file here, or{' '}
              <button
                type="button"
                className="text-blue-600 hover:text-blue-500 font-medium"
                onClick={() => fileInputRef.current?.click()}
              >
                browse
              </button>
            </div>
            <p className="text-xs text-gray-500">Only .xlsx files are accepted</p>
          </div>
        )}
      </div>

      <div className="mt-4 space-y-3">
        <div className="flex space-x-3">
          <button
            onClick={handleUpload}
            disabled={!selectedFile || uploadMutation.isPending}
            className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
          >
            {uploadMutation.isPending ? 'Uploading...' : 'Upload File'}
          </button>
          {selectedFile && (
            <button
              onClick={handleReset}
              className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
            >
              Reset
            </button>
          )}
        </div>

        {uploadMutation.isSuccess && uploadMutation.data && (
          <div className="bg-green-50 border border-green-200 rounded-md p-3">
            <div className="text-sm font-medium text-green-800 mb-1">
              Upload Successful
            </div>
            <div className="text-xs text-green-600 space-y-1">
              <div>Imported: {uploadMutation.data.imported}</div>
              <div>Updated: {uploadMutation.data.updated}</div>
              <div>Skipped: {uploadMutation.data.skipped}</div>
              <div>Total Rows: {uploadMutation.data.total_rows}</div>
            </div>
          </div>
        )}

        {uploadMutation.isError && (
          <div className="bg-red-50 border border-red-200 rounded-md p-3">
            <div className="text-sm font-medium text-red-800 mb-1">
              Upload Failed
            </div>
            <div className="text-xs text-red-600">
              {uploadMutation.error?.message || 'An error occurred during upload'}
            </div>
          </div>
        )}

        {uploadMutation.isSuccess && uploadMutation.data && uploadMutation.data.errors.length > 0 && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-md p-3">
            <div className="text-sm font-medium text-yellow-800 mb-1">
              Errors Found
            </div>
            <div className="text-xs text-yellow-700 space-y-1">
              {uploadMutation.data.errors.map((error, index) => (
                <div key={index}>{error}</div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default FileUploadCard;