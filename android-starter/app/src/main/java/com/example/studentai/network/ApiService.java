package com.example.studentai.network;

import com.example.studentai.model.RagRequest;
import com.example.studentai.model.RagResponse;

import retrofit2.Call;
import retrofit2.http.Body;
import retrofit2.http.POST;

public interface ApiService {
    @POST("rag_chat")
    Call<RagResponse> ragChat(@Body RagRequest request);
}
