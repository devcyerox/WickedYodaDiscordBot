FROM gcr.io/oss-fuzz-base/base-builder-python

RUN git clone --depth 1 https://github.com/wickedyoda/WickedYodaDiscordBot.git "$SRC/bot"

WORKDIR $SRC/bot

COPY build.sh $SRC/
