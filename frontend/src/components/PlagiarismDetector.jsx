import React, { useState } from 'react';
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import axios from 'axios';
import { toast } from 'sonner';
import ResultsDisplay from './ResultsDisplay';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const PlagiarismDetector = () => {
  const [files, setFiles] = useState([]);
  const [dragActive, setDragActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const droppedFiles = Array.from(e.dataTransfer.files);
    addFiles(droppedFiles);
  };

  const handleFileInput = (e) => {
    const selectedFiles = Array.from(e.target.files);
    addFiles(selectedFiles);
  };

  const addFiles = (newFiles) => {
    const txtFiles = newFiles.filter(file => file.name.endsWith('.txt'));
    
    if (txtFiles.length !== newFiles.length) {
      toast.error('Only .txt files are allowed');
    }

    if (txtFiles.length === 0) return;

    const totalFiles = files.length + txtFiles.length;
    if (totalFiles > 10) {
      toast.error('Maximum 10 files allowed');
      return;
    }

    setFiles(prev => [...prev, ...txtFiles]);
    toast.success(`${txtFiles.length} file(s) added`);
  };

  const removeFile = (index) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };

  const handleCompare = async () => {
    if (files.length < 2) {
      toast.error('Please upload at least 2 files');
      return;
    }

    setLoading(true);
    setResults(null);

    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('files', file);
      });

      const response = await axios.post(`${API}/compare-documents`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setResults(response.data);
      toast.success('Analysis complete!');
    } catch (error) {
      console.error('Error comparing documents:', error);
      toast.error(error.response?.data?.detail || 'Failed to compare documents');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFiles([]);
    setResults(null);
  };

  return (
    <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold text-gray-900 mb-4">
            Plagiarism Detection System
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Upload multiple text files and compare them using advanced algorithms
          </p>
        </div>

        {/* Upload Section */}
        {!results && (
          <Card className="p-8 mb-8 bg-white/80 backdrop-blur-sm shadow-lg border-2 border-gray-200">
            <div
              data-testid="drop-zone"
              className={`relative border-3 border-dashed rounded-2xl p-12 transition-all ${
                dragActive
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-300 hover:border-gray-400 bg-gray-50'
              }`}
              onDragEnter={handleDrag}
              onDragOver={handleDrag}
              onDragLeave={handleDrag}
              onDrop={handleDrop}
            >
              <input
                data-testid="file-input"
                type="file"
                multiple
                accept=".txt"
                onChange={handleFileInput}
                className="hidden"
                id="file-upload"
              />

              <div className="text-center">
                <Upload className="mx-auto h-16 w-16 text-gray-400 mb-4" />
                <p className="text-xl font-semibold text-gray-700 mb-2">
                  Drag and drop your .txt files here
                </p>
                <p className="text-gray-500 mb-6">or</p>
                <label htmlFor="file-upload">
                  <Button
                    data-testid="browse-files-button"
                    type="button"
                    onClick={() => document.getElementById('file-upload').click()}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 rounded-full font-medium shadow-md transition-all hover:shadow-lg"
                  >
                    Browse Files
                  </Button>
                </label>
                <p className="text-sm text-gray-400 mt-4">
                  Upload 2-10 files • .txt format only
                </p>
              </div>
            </div>

            {/* File List */}
            {files.length > 0 && (
              <div className="mt-8">
                <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
                  <FileText className="h-5 w-5" />
                  Uploaded Files ({files.length})
                </h3>
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {files.map((file, index) => (
                    <div
                      key={index}
                      data-testid={`file-item-${index}`}
                      className="flex items-center justify-between p-4 bg-white rounded-lg border border-gray-200 shadow-sm hover:shadow-md transition-shadow"
                    >
                      <div className="flex items-center gap-3">
                        <CheckCircle className="h-5 w-5 text-green-500" />
                        <span className="text-gray-700 font-medium">{file.name}</span>
                        <span className="text-sm text-gray-400">
                          ({(file.size / 1024).toFixed(2)} KB)
                        </span>
                      </div>
                      <Button
                        data-testid={`remove-file-${index}`}
                        variant="ghost"
                        size="sm"
                        onClick={() => removeFile(index)}
                        className="text-red-500 hover:text-red-700 hover:bg-red-50"
                      >
                        Remove
                      </Button>
                    </div>
                  ))}
                </div>

                <div className="flex gap-4 mt-6">
                  <Button
                    data-testid="compare-button"
                    onClick={handleCompare}
                    disabled={loading || files.length < 2}
                    className="flex-1 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white py-6 rounded-xl font-semibold text-lg shadow-lg transition-all hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {loading ? (
                      <>
                        <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                        Analyzing...
                      </>
                    ) : (
                      'Compare Documents'
                    )}
                  </Button>
                  <Button
                    data-testid="clear-button"
                    onClick={handleReset}
                    variant="outline"
                    className="px-8 py-6 rounded-xl font-semibold border-2 hover:bg-gray-100"
                  >
                    Clear All
                  </Button>
                </div>
              </div>
            )}
          </Card>
        )}

        {/* Results Section */}
        {results && (
          <div>
            <ResultsDisplay results={results} onReset={handleReset} />
          </div>
        )}
      </div>
    </div>
  );
};

export default PlagiarismDetector;