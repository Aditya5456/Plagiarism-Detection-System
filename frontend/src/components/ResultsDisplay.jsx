import React from 'react';
import { ArrowLeft, FileText } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';

const ResultsDisplay = ({ results, onReset }) => {
  const getColorClass = (percentage) => {
    if (percentage >= 70) return 'text-red-600 bg-red-50';
    if (percentage >= 40) return 'text-yellow-600 bg-yellow-50';
    return 'text-green-600 bg-green-50';
  };

  const getSimilarityLabel = (percentage) => {
    if (percentage >= 70) return 'High Similarity';
    if (percentage >= 40) return 'Moderate Similarity';
    return 'Low Similarity';
  };

  return (
    <div data-testid="results-container">
      {/* Header */}
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-gray-900 mb-2">Analysis Results</h2>
          <p className="text-gray-600">
            Comparing {results.file_names.length} documents • {results.results.length} pair(s)
          </p>
        </div>
        <Button
          data-testid="new-comparison-button"
          onClick={onReset}
          className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-full font-medium shadow-md transition-all hover:shadow-lg flex items-center gap-2"
        >
          <ArrowLeft className="h-4 w-4" />
          New Comparison
        </Button>
      </div>

      {/* Results Grid */}
      <div className="space-y-6">
        {results.results.map((result, index) => (
          <Card
            key={index}
            data-testid={`result-card-${index}`}
            className="p-6 bg-white shadow-lg border-2 border-gray-200 hover:shadow-xl transition-shadow"
          >
            {/* File Names */}
            <div className="mb-6 pb-4 border-b border-gray-200">
              <div className="flex items-center gap-4 text-gray-700">
                <FileText className="h-5 w-5 text-blue-500" />
                <span className="font-semibold">{result.file1}</span>
                <span className="text-gray-400">vs</span>
                <span className="font-semibold">{result.file2}</span>
              </div>
            </div>

            {/* Similarity Scores */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Token Matching */}
              <div className="text-center">
                <div className="mb-2">
                  <p className="text-sm font-medium text-gray-600 mb-3">Token Matching</p>
                  <div
                    data-testid={`token-score-${index}`}
                    className={`inline-flex items-center justify-center w-24 h-24 rounded-full ${getColorClass(
                      result.token_matching
                    )} font-bold text-2xl shadow-md`}
                  >
                    {result.token_matching}%
                  </div>
                </div>
                <p className="text-xs text-gray-500 mt-2">
                  {getSimilarityLabel(result.token_matching)}
                </p>
              </div>

              {/* Cosine Similarity */}
              <div className="text-center">
                <div className="mb-2">
                  <p className="text-sm font-medium text-gray-600 mb-3">Cosine Similarity</p>
                  <div
                    data-testid={`cosine-score-${index}`}
                    className={`inline-flex items-center justify-center w-24 h-24 rounded-full ${getColorClass(
                      result.cosine_similarity
                    )} font-bold text-2xl shadow-md`}
                  >
                    {result.cosine_similarity}%
                  </div>
                </div>
                <p className="text-xs text-gray-500 mt-2">
                  {getSimilarityLabel(result.cosine_similarity)}
                </p>
              </div>

              {/* LCS Similarity */}
              <div className="text-center">
                <div className="mb-2">
                  <p className="text-sm font-medium text-gray-600 mb-3">LCS Similarity</p>
                  <div
                    data-testid={`lcs-score-${index}`}
                    className={`inline-flex items-center justify-center w-24 h-24 rounded-full ${getColorClass(
                      result.lcs_similarity
                    )} font-bold text-2xl shadow-md`}
                  >
                    {result.lcs_similarity}%
                  </div>
                </div>
                <p className="text-xs text-gray-500 mt-2">
                  {getSimilarityLabel(result.lcs_similarity)}
                </p>
              </div>
            </div>

            {/* Algorithm Info */}
            <div className="mt-6 pt-4 border-t border-gray-200">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs text-gray-500">
                <div>
                  <p className="font-medium text-gray-700 mb-1">Token Matching</p>
                  <p>Compares unique words between documents</p>
                </div>
                <div>
                  <p className="font-medium text-gray-700 mb-1">Cosine Similarity</p>
                  <p>Uses word frequency vectors for comparison</p>
                </div>
                <div>
                  <p className="font-medium text-gray-700 mb-1">LCS Similarity</p>
                  <p>Finds longest common word sequence</p>
                </div>
              </div>
            </div>
          </Card>
        ))}
      </div>

      {/* Legend */}
      <Card className="mt-8 p-6 bg-gray-50 border-2 border-gray-200">
        <h3 className="font-semibold text-gray-800 mb-4">Similarity Scale</h3>
        <div className="flex flex-wrap gap-6">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 rounded-full bg-green-500"></div>
            <span className="text-sm text-gray-600">0-39%: Low Similarity</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 rounded-full bg-yellow-500"></div>
            <span className="text-sm text-gray-600">40-69%: Moderate Similarity</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 rounded-full bg-red-500"></div>
            <span className="text-sm text-gray-600">70-100%: High Similarity</span>
          </div>
        </div>
      </Card>
    </div>
  );
};

export default ResultsDisplay;