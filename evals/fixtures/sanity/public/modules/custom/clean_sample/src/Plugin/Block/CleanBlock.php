<?php

namespace Drupal\clean_sample\Plugin\Block;

use Drupal\Core\Block\Attribute\Block;
use Drupal\Core\Block\BlockBase;
use Drupal\Core\StringTranslation\TranslatableMarkup;

/**
 * Displays a small card.
 */
#[Block(id: 'clean_sample_card', admin_label: new TranslatableMarkup('Clean card'))]
final class CleanBlock extends BlockBase {

  /**
   * {@inheritdoc}
   */
  public function build(): array {
    return ['#theme' => 'clean_sample_card', '#title' => $this->t('Hello')];
  }

}
