<?php

namespace Drupal\plain_notice\Controller;

use Drupal\Core\DependencyInjection\ContainerInjectionInterface;
use Drupal\Core\StringTranslation\StringTranslationTrait;
use Drupal\Core\StringTranslation\TranslationInterface;
use Symfony\Component\DependencyInjection\ContainerInterface;
use Symfony\Component\HttpFoundation\Response;

/**
 * Serves the plain-text welcome notice.
 */
final class NoticeController implements ContainerInjectionInterface {

  use StringTranslationTrait;

  /**
   * Constructs a notice controller.
   *
   * @param \Drupal\Core\StringTranslation\TranslationInterface $string_translation
   *   The string translation service.
   */
  public function __construct(TranslationInterface $string_translation) {
    $this->setStringTranslation($string_translation);
  }

  /**
   * {@inheritdoc}
   */
  public static function create(ContainerInterface $container): static {
    return new static($container->get('string_translation'));
  }

  /**
   * Returns the welcome notice in the current interface language.
   */
  public function page(): Response {
    return new Response((string) $this->t('Welcome'), Response::HTTP_OK, [
      'Content-Type' => 'text/plain; charset=UTF-8',
      'Cache-Control' => 'private, no-store',
    ]);
  }

}
