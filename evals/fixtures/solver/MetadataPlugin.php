<?php

namespace Fixture\Metadata;

use Composer\Composer;
use Composer\IO\IOInterface;
use Composer\Package\Package;
use Composer\Plugin\PluginInterface;
use Composer\Repository\ArrayRepository;

/**
 * Supplies one synthetic package to the isolated Composer test.
 */
final class MetadataPlugin implements PluginInterface {

  public function activate(Composer $composer, IOInterface $io): void {
    $package = new Package('fixture/plugin-provided', '1.0.0.0', '1.0.0');
    $package->setType('metapackage');
    $composer->getRepositoryManager()->addRepository(new ArrayRepository([$package]));
    $io->writeError('Synthetic fixture metadata plugin active');
  }

  public function deactivate(Composer $composer, IOInterface $io): void {}

  public function uninstall(Composer $composer, IOInterface $io): void {}

}
