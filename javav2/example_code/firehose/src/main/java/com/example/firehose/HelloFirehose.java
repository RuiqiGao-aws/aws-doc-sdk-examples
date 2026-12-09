// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0

package com.example.firehose;

// snippet-start:[firehose.java2.hello.main]
import software.amazon.awssdk.services.firehose.FirehoseClient;
import software.amazon.awssdk.services.firehose.model.FirehoseException;
import software.amazon.awssdk.services.firehose.model.ListDeliveryStreamsResponse;

import java.util.List;

public class HelloFirehose {

    public static void main(String[] args) {
        try (FirehoseClient firehoseClient = FirehoseClient.create()) {
            listDeliveryStreams(firehoseClient);
        }
    }

    /**
     * Lists the Amazon Data Firehose delivery streams in the current account and region.
     *
     * @param firehoseClient the Firehose client used to make the API call
     * @return the ListDeliveryStreamsResponse from the service
     */
    public static ListDeliveryStreamsResponse listDeliveryStreams(FirehoseClient firehoseClient) {
        try {
            ListDeliveryStreamsResponse response = firehoseClient.listDeliveryStreams(builder -> {
            });

            List<String> streamNames = response.deliveryStreamNames();
            System.out.println("Hello, Amazon Data Firehose! Your account has "
                    + streamNames.size() + " delivery stream(s).");

            if (streamNames.isEmpty()) {
                System.out.println("No Firehose streams found in this account/region.");
            } else {
                for (String name : streamNames) {
                    System.out.println("  - " + name);
                }
            }

            if (response.hasMoreDeliveryStreams()) {
                System.out.println("Note: Additional delivery streams exist beyond those listed.");
            }

            return response;

        } catch (FirehoseException e) {
            System.err.println("Error listing Firehose delivery streams: " + e.getMessage());
            throw e;
        }
    }
}
// snippet-end:[firehose.java2.hello.main]
