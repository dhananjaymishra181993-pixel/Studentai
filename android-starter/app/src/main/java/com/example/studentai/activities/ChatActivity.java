package com.example.studentai.activities;

import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;

import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.example.studentai.adapter.ChatAdapter;
import com.example.studentai.model.ChatMessage;
import com.example.studentai.model.RagRequest;
import com.example.studentai.model.RagResponse;
import com.example.studentai.network.ApiClient;
import com.example.studentai.network.ApiService;

import java.util.ArrayList;
import java.util.List;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class ChatActivity extends AppCompatActivity {

    private RecyclerView rv;
    private EditText etMessage;
    private Button btnSend;
    private ChatAdapter adapter;
    private List<ChatMessage> messages = new ArrayList<>();

    // Emulator BASE_URL -> RAG server port 8001
    private static final String BASE_URL = "http://10.0.2.2:8001/";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(com.example.studentai.R.layout.activity_chat);

        rv = findViewById(R.id.rvChat);
        etMessage = findViewById(R.id.etMessage);
        btnSend = findViewById(R.id.btnSend);

        adapter = new ChatAdapter(messages);
        rv.setLayoutManager(new LinearLayoutManager(this));
        rv.setAdapter(adapter);

        btnSend.setOnClickListener(v -> {
            String text = etMessage.getText().toString().trim();
            if (text.isEmpty()) return;
            sendMessage(text);
            etMessage.setText("");
        });
    }

    private void sendMessage(String text) {
        ChatMessage userMsg = new ChatMessage(text, true, System.currentTimeMillis());
        messages.add(userMsg);
        adapter.notifyItemInserted(messages.size()-1);
        rv.scrollToPosition(messages.size()-1);

        ApiService api = ApiClient.getApiService(BASE_URL);
        Call<RagResponse> call = api.ragChat(new RagRequest(text));
        call.enqueue(new Callback<RagResponse>() {
            @Override
            public void onResponse(Call<RagResponse> call, Response<RagResponse> response) {
                String answer = "No answer";
                if (response.isSuccessful() && response.body() != null) {
                    answer = response.body().getAnswer();
                } else if (response.errorBody() != null) {
                    answer = "Server error";
                }
                ChatMessage aiMsg = new ChatMessage(answer, false, System.currentTimeMillis());
                messages.add(aiMsg);
                runOnUiThread(() -> {
                    adapter.notifyItemInserted(messages.size()-1);
                    rv.scrollToPosition(messages.size()-1);
                });
            }

            @Override
            public void onFailure(Call<RagResponse> call, Throwable t) {
                ChatMessage aiMsg = new ChatMessage("Network error: " + t.getMessage(), false, System.currentTimeMillis());
                messages.add(aiMsg);
                runOnUiThread(() -> {
                    adapter.notifyItemInserted(messages.size()-1);
                    rv.scrollToPosition(messages.size()-1);
                });
            }
        });
    }
}
