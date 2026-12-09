// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0

package com.example.firehose;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import software.amazon.awssdk.services.firehose.FirehoseClient;
import software.amazon.awssdk.services.firehose.model.FirehoseException;
import software.amazon.awssdk.services.firehose.model.ListDeliveryStreamsResponse;

import java.util.function.Consumer;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class HelloFirehoseTest {

    @Mock
    private FirehoseClient firehoseClient;

    @Test
    void listDeliveryStreams_returnsStreams() {
        ListDeliveryStreamsResponse mockResponse = ListDeliveryStreamsResponse.builder()
                .deliveryStreamNames("stream-one", "stream-two", "stream-three")
                .hasMoreDeliveryStreams(false)
                .build();

        when(firehoseClient.listDeliveryStreams(any(Consumer.class))).thenReturn(mockResponse);

        ListDeliveryStreamsResponse result = HelloFirehose.listDeliveryStreams(firehoseClient);

        assertEquals(3, result.deliveryStreamNames().size());
        assertEquals("stream-one", result.deliveryStreamNames().get(0));
    }

    @Test
    void listDeliveryStreams_emptyList() {
        ListDeliveryStreamsResponse mockResponse = ListDeliveryStreamsResponse.builder()
                .hasMoreDeliveryStreams(false)
                .build();

        when(firehoseClient.listDeliveryStreams(any(Consumer.class))).thenReturn(mockResponse);

        ListDeliveryStreamsResponse result = HelloFirehose.listDeliveryStreams(firehoseClient);

        assertEquals(0, result.deliveryStreamNames().size());
    }

    @Test
    void listDeliveryStreams_throwsFirehoseException() {
        FirehoseException firehoseException = (FirehoseException) FirehoseException.builder()
                .message("Service unavailable")
                .build();

        when(firehoseClient.listDeliveryStreams(any(Consumer.class))).thenThrow(firehoseException);

        assertThrows(FirehoseException.class, () -> HelloFirehose.listDeliveryStreams(firehoseClient));
    }
}
