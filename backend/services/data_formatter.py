from typing_extensions import List, Dict, Any


def data_formatter(comment_data: List[Dict], transcript_data: List[Dict]) -> Dict[str, Any]:



    return {
        "comments": comment_data,
        "transcripts": transcript_data
    }

