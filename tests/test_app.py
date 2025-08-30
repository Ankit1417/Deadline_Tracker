import pytest
from main import create_app, InMemoryRepo

@pytest.fixture()
def client():
    app = create_app(repo=InMemoryRepo())
    app.config.update(TESTING=True)
    return app.test_client()

def test_add_and_toggle_task(client):
    resp = client.post('/task', data={
        'title': 'Report',
        'course': 'CSE101',
        'due': '2025-08-31T12:30',
        'priority': 'High',
        'note': 'Submit PDF'
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert b'Task added' in resp.data

    # Should list the task on the dashboard
    resp = client.get('/')
    assert b'Report' in resp.data

    # Find task id by parsing page (rough check)
    # Toggle first task
    # Since InMemoryRepo assigns '1' as first id, we can use it:
    resp = client.post('/task/1/toggle', follow_redirects=True)
    assert resp.status_code == 200

def test_delete_task(client):
    client.post('/task', data={
        'title': 'Demo',
        'course': 'CSE201',
        'due': '2025-08-31T18:00',
        'priority': 'Medium',
        'note': ''
    }, follow_redirects=True)
    resp = client.post('/task/1/delete', follow_redirects=True)
    assert b'Task deleted' in resp.data
