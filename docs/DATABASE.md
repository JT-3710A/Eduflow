# EduFlow Database Structure

The app uses a flat JSON file (ackend/data/progress_data.json) for persistence.

## Schema

`json
{
  "user_id": {
    "quiz_results": [
      {
        "quiz_id": "uuid",
        "topic": "Machine Learning",
        "score": 0.8,
        "answers": [],
        "timestamp": "2024-01-01T00:00:00Z"
      }
    ],
    "progress": {
      "Machine Learning": 0.8,
      "Deep Learning": 0.5
    }
  }
}
`

## Notes
- All data is stored in a single file for simplicity.
- Use ProgressDatabase class in ackend/models/progress_database.py to read/write.
- The FAISS index is stored separately in ackend/faiss_index/index.faiss.
