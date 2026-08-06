# Build stage
FROM python:3.10-slim-buster as builder

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create and activate virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Install Python dependencies
COPY desktopappchro/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Final stage
FROM python:3.10-slim-buster

# Install runtime dependencies including X11 and Qt
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pyqt5 \
    libgl1-mesa-glx \
    libxcb1 \
    libxcb-xinerama0 \
    libxcb-randr0 \
    libxcb-xtest0 \
    libxcb-shape0 \
    libxcb-xkb1 \
    libxcb-xfixes0 \
    libxcb-render-util0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-util1 \
    libxcb-xinerama0 \
    libxcb-xkb1 \
    libxcb-xrm0 \
    libxcb-xtest0 \
    libxcb-xv0 \
    libxcb-xvmc0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-shape0 \
    libxcb-sync1 \
    libxcb-xfixes0 \
    libxcb-xinerama0 \
    libxcb-xkb1 \
    libxcb-xrm0 \
    libxcb-xtest0 \
    libxcb-xv0 \
    libxcb-xvmc0 \
    x11-apps \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy only necessary application files
COPY desktopappchro/ desktopappchro/
COPY config.py .

# Set environment variables
ENV DISPLAY=:0
ENV PYTHONUNBUFFERED=1
ENV QT_DEBUG_PLUGINS=1
ENV QT_X11_NO_MITSHM=1

# Default command
CMD ["python3", "desktopappchro/login.py"] 