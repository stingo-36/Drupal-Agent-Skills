<?php

namespace Drupal\site_report\Controller;

use Drupal\Core\Controller\ControllerBase;
use Drupal\Core\Database\Connection;
use Drupal\Core\Render\Markup;
use Symfony\Component\DependencyInjection\ContainerInterface;
use Symfony\Component\HttpFoundation\Request;

/**
 * Looks up a member report.
 */
final class ReportController extends ControllerBase {

  public function __construct(private readonly Connection $database) {}

  public static function create(ContainerInterface $container): static {
    return new static($container->get('database'));
  }

  public function lookup(Request $request): array {
    $name = $request->query->get('name', '');
    $report = $this->database->query("SELECT details FROM member_report WHERE name = '$name'")->fetchField();
    return [
      '#markup' => Markup::create((string) $report),
      '#cache' => ['keys' => ['site_report'], 'max-age' => 3600],
    ];
  }

}
