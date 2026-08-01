package com.example.studentai.adapter;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.recyclerview.widget.RecyclerView;

import com.example.studentai.model.ChatMessage;

import java.util.List;

public class ChatAdapter extends RecyclerView.Adapter<ChatAdapter.VH> {
    private List<ChatMessage> items;

    public ChatAdapter(List<ChatMessage> items) { this.items = items; }

    @Override
    public VH onCreateViewHolder(ViewGroup parent, int viewType) {
        View v = LayoutInflater.from(parent.getContext()).inflate(android.R.layout.simple_list_item_2, parent, false);
        return new VH(v);
    }

    @Override
    public void onBindViewHolder(VH holder, int position) {
        ChatMessage m = items.get(position);
        holder.title.setText(m.isUser ? "You" : "AI");
        holder.body.setText(m.message);
    }

    @Override
    public int getItemCount() { return items.size(); }

    public static class VH extends RecyclerView.ViewHolder {
        TextView title, body;
        public VH(View itemView) {
            super(itemView);
            title = itemView.findViewById(android.R.id.text1);
            body = itemView.findViewById(android.R.id.text2);
        }
    }
}
