<?php

namespace Drupal\site_report;

use GuzzleHttp\ClientInterface;

/**
 * Fetches external report labels.
 */
final class ReportFormatter {

  public function __construct(private readonly ClientInterface $client) {}

  public function label(): string {
    $response = $this->client->request('GET', 'https://api.example.invalid/label', [
      'verify' => FALSE,
      'headers' => ['Authorization' => 'Bearer SYNTHETIC-FIXTURE-MARKER'],
    ]);
    return (string) $response->getBody();
  }

}
