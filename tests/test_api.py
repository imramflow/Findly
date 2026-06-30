import pytest
import json


class TestHealthCheck:
    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'


class TestAnalysisAPI:
    def test_start_analysis_missing_url(self, client):
        """Test analysis endpoint with missing URL"""
        response = client.post('/api/analyze', json={})
        assert response.status_code == 400

    def test_start_analysis_invalid_url(self, client):
        """Test analysis endpoint with invalid URL"""
        response = client.post('/api/analyze', json={'url': 'not-a-url'})
        assert response.status_code == 400

    def test_start_analysis_valid_url(self, client):
        """Test analysis endpoint with valid URL"""
        response = client.post(
            '/api/analyze',
            json={'url': 'https://example.com'}
        )
        assert response.status_code == 202
        data = json.loads(response.data)
        assert 'jobId' in data
        assert data['status'] == 'queued'

    def test_get_analysis_not_found(self, client):
        """Test get non-existent analysis"""
        response = client.get('/api/analysis/nonexistent')
        assert response.status_code == 404

    def test_get_analysis(self, client):
        """Test get analysis after creation"""
        # Create analysis
        create_response = client.post(
            '/api/analyze',
            json={'url': 'https://example.com'}
        )
        job_id = json.loads(create_response.data)['jobId']

        # Retrieve analysis
        response = client.get(f'/api/analysis/{job_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['id'] == job_id
        assert data['url'] == 'https://example.com'
        assert data['status'] == 'queued'

    def test_list_analyses(self, client):
        """Test listing analyses"""
        # Create multiple analyses
        for i in range(3):
            client.post(
                '/api/analyze',
                json={'url': f'https://example{i}.com'}
            )

        # List analyses
        response = client.get('/api/analyses')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['total'] >= 3
        assert len(data['analyses']) >= 3

    def test_delete_analysis(self, client):
        """Test deleting analysis"""
        # Create analysis
        create_response = client.post(
            '/api/analyze',
            json={'url': 'https://example.com'}
        )
        job_id = json.loads(create_response.data)['jobId']

        # Delete analysis
        response = client.delete(f'/api/analysis/{job_id}')
        assert response.status_code == 200

        # Verify deletion
        get_response = client.get(f'/api/analysis/{job_id}')
        assert get_response.status_code == 404


class TestAppStatus:
    def test_status_endpoint(self, client):
        """Test app status endpoint"""
        response = client.get('/api/status')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'running'
        assert 'en' in data['languages']
        assert 'fr' in data['languages']
        assert 'ar' in data['languages']
