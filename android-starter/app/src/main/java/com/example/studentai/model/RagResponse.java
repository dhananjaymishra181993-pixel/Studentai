package com.example.studentai.model;

import java.util.List;
import java.util.Map;

public class RagResponse {
    private String answer;
    private int retrieved_count;
    private List<Map<String, Object>> retrieved;

    public String getAnswer() { return answer; }
    public int getRetrieved_count() { return retrieved_count; }
    public List<Map<String, Object>> getRetrieved() { return retrieved; }
}
