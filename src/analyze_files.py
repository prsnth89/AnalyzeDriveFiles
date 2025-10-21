import streamlit as st
import os
import pandas as pd
import sys

# ... (Keep the convert_bytes function as it is) ...
def convert_bytes(bytes_size):
    if bytes_size >= 1099511627776:
        size = bytes_size / 1099511627776
        unit = 'TB'
    elif bytes_size >= 1073741824:
        size = bytes_size / 1073741824
        unit = 'GB'
    # ... (rest of the function) ...
    elif bytes_size >= 1048576:
        size = bytes_size / 1048576
        unit = 'MB'
    elif bytes_size >= 1024:
        size = bytes_size / 1024
        unit = 'KB'
    else:
        size = bytes_size
        unit = 'Bytes'
    return f"{size:.2f} {unit}"


# Function to get files and their sizes with a minimum size filter
def get_files_with_size(start_path, min_size_bytes=0):
    file_data = []
    for dirpath, _, filenames in os.walk(start_path):
        for f in filenames:
            file_path = os.path.join(dirpath, f)
            try:
                if not os.path.islink(file_path):
                    file_size_bytes = os.path.getsize(file_path)
                    
                    # Apply the minimum size filter here
                    if file_size_bytes >= min_size_bytes:
                        file_size_readable = convert_bytes(file_size_bytes)
                        file_data.append({
                            'Location': dirpath,
                            'File Name': f,
                            'Size (Bytes)': file_size_bytes,
                            'Size': file_size_readable
                        })
            except (FileNotFoundError, PermissionError):
                continue
    return pd.DataFrame(file_data)

# --- Streamlit App Interface ---
st.title("Drive File Size Analyzer (Filter > 1GB)")

# Define the 1GB threshold for the input widget
ONE_GB_BYTES = 1073741824

st.write("Enter the directory path you want to scan:")

default_path = "C:\\" if os.name == 'nt' else "/"
scan_path = st.text_input("Directory Path", default_path)

# Set the minimum size input to 1 GB by default
min_size_gb = st.number_input("Minimum File Size (GB)", min_value=0.0, value=1.0, step=0.5)
min_size_bytes = min_size_gb * ONE_GB_BYTES

if st.button("Start Scan"):
    if os.path.isdir(scan_path):
        with st.spinner(f"Scanning files in {scan_path} larger than {min_size_gb} GB..."):
            df = get_files_with_size(scan_path, min_size_bytes)
        
        st.success("Scan Complete!")

        st.write(f"Found {len(df)} files greater than {min_size_gb} GB.")
        
        # Display the data in an interactive table
        st.dataframe(df[['File Name', 'Size', 'Location', 'Size (Bytes)']], use_container_width=True)
        
        if not df.empty:
            st.subheader(f"Top {min(10, len(df))} Largest Files")
            top_files = df.sort_values(by='Size (Bytes)', ascending=False).head(10)
            st.table(top_files[['File Name', 'Size', 'Location']])

    else:
        st.error("Invalid path provided. Please enter a valid directory.")
