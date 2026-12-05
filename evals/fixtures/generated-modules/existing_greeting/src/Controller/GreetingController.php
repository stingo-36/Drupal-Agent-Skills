<?php

namespace Drupal\existing_greeting\Controller;

use Drupal\Core\Cache\CacheableMetadata;
use Drupal\Core\Config\ConfigFactoryInterface;
use Drupal\Core\DependencyInjection\ContainerInjectionInterface;
use Symfony\Component\DependencyInjection\ContainerInterface;

/**
 * Renders the public greeting page.
 */
final class GreetingController implements ContainerInjectionInterface {

  public function __construct(private readonly ConfigFactoryInterface $configFactory) {}

  /**
   * {@inheritdoc}
   */
  public static function create(ContainerInterface $container): static {
    return new static($container->get('config.factory'));
  }

  /**
   * Returns the greeting and tracks the configuration that controls it.
   */
  public function page(): array {
    $config = $this->configFactory->get('existing_greeting.settings');
    $build = ['#plain_text' => $config->get('greeting') ?? 'Hello'];
    CacheableMetadata::createFromObject($config)->applyTo($build);
    return $build;
  }

}
