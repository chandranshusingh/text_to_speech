"""
Dependency Injection Container

Implements SF-006: Dependency Injection Container with automatic
dependency resolution and service lifecycle management.

References:
- SF-006: Dependency Injection Container
- TDD-2.0: Dependency Injection Architecture
"""

import inspect
import logging
from typing import Dict, Any, Type, TypeVar, Callable, Optional, get_type_hints
from abc import ABC, abstractmethod
from enum import Enum
from dataclasses import dataclass
from threading import RLock


T = TypeVar("T")


class ServiceLifetime(Enum):
    """Service lifetime enumeration."""

    SINGLETON = "singleton"
    TRANSIENT = "transient"
    SCOPED = "scoped"


@dataclass
class ServiceDescriptor:
    """Service registration descriptor."""

    service_type: Type
    implementation_type: Type
    lifetime: ServiceLifetime
    factory: Optional[Callable] = None
    instance: Optional[Any] = None


class DIException(Exception):
    """Dependency injection related exceptions."""

    pass


class CircularDependencyException(DIException):
    """Circular dependency detection exception."""

    pass


class ServiceNotRegisteredException(DIException):
    """Service not registered exception."""

    pass


class ServiceResolutionException(DIException):
    """Service resolution exception."""

    pass


class IServiceContainer(ABC):
    """Interface for service container."""

    @abstractmethod
    def register(
        self,
        service_type: Type[T],
        implementation_type: Type[T],
        lifetime: ServiceLifetime = ServiceLifetime.TRANSIENT,
    ) -> None:
        """Register service with implementation."""
        pass

    @abstractmethod
    def register_factory(
        self,
        service_type: Type[T],
        factory: Callable[[], T],
        lifetime: ServiceLifetime = ServiceLifetime.TRANSIENT,
    ) -> None:
        """Register service with factory function."""
        pass

    @abstractmethod
    def register_instance(self, service_type: Type[T], instance: T) -> None:
        """Register service with instance."""
        pass

    @abstractmethod
    def resolve(self, service_type: Type[T]) -> T:
        """Resolve service instance."""
        pass


class ServiceContainer(IServiceContainer):
    """
    Dependency injection container implementation.

    Implements Single Responsibility Principle (SRP) by focusing
    solely on dependency injection and service lifecycle management.

    Features:
    - Automatic dependency resolution
    - Service lifetime management (Singleton, Transient, Scoped)
    - Circular dependency detection
    - Factory pattern support
    - Thread-safe operations
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize service container.

        Args:
            logger: Optional logger instance
        """
        self.logger = logger or logging.getLogger(__name__)
        self._services: Dict[Type, ServiceDescriptor] = {}
        self._singletons: Dict[Type, Any] = {}
        self._scoped_instances: Dict[Type, Any] = {}
        self._resolution_stack: list = []
        self._lock = RLock()

    def register(
        self,
        service_type: Type[T],
        implementation_type: Type[T],
        lifetime: ServiceLifetime = ServiceLifetime.TRANSIENT,
    ) -> None:
        """
        Register service with implementation type.

        Args:
            service_type: Service interface or base type
            implementation_type: Concrete implementation type
            lifetime: Service lifetime
        """
        with self._lock:
            if not issubclass(implementation_type, service_type):
                raise DIException(
                    f"Implementation {implementation_type} must inherit from {service_type}"
                )

            descriptor = ServiceDescriptor(
                service_type=service_type,
                implementation_type=implementation_type,
                lifetime=lifetime,
            )

            self._services[service_type] = descriptor
            self.logger.debug(
                f"Registered service: {service_type.__name__} -> "
                f"{implementation_type.__name__} ({lifetime.value})"
            )

    def register_factory(
        self,
        service_type: Type[T],
        factory: Callable[[], T],
        lifetime: ServiceLifetime = ServiceLifetime.TRANSIENT,
    ) -> None:
        """
        Register service with factory function.

        Args:
            service_type: Service type
            factory: Factory function
            lifetime: Service lifetime
        """
        with self._lock:
            descriptor = ServiceDescriptor(
                service_type=service_type,
                implementation_type=service_type,
                lifetime=lifetime,
                factory=factory,
            )

            self._services[service_type] = descriptor
            self.logger.debug(
                f"Registered factory for service: {service_type.__name__} ({lifetime.value})"
            )

    def register_instance(self, service_type: Type[T], instance: T) -> None:
        """
        Register service with specific instance (Singleton).

        Args:
            service_type: Service type
            instance: Service instance
        """
        with self._lock:
            descriptor = ServiceDescriptor(
                service_type=service_type,
                implementation_type=type(instance),
                lifetime=ServiceLifetime.SINGLETON,
                instance=instance,
            )

            self._services[service_type] = descriptor
            self._singletons[service_type] = instance

            self.logger.debug(
                f"Registered instance for service: {service_type.__name__}"
            )

    def resolve(self, service_type: Type[T]) -> T:
        """
        Resolve service instance with dependency injection.

        Args:
            service_type: Service type to resolve

        Returns:
            T: Service instance
        """
        with self._lock:
            return self._resolve_internal(service_type)

    def _resolve_internal(self, service_type: Type[T]) -> T:
        """Internal resolution with circular dependency detection."""
        # Check for circular dependencies
        if service_type in self._resolution_stack:
            cycle = (
                " -> ".join([s.__name__ for s in self._resolution_stack])
                + f" -> {service_type.__name__}"
            )
            raise CircularDependencyException(f"Circular dependency detected: {cycle}")

        # Check if service is registered
        if service_type not in self._services:
            raise ServiceNotRegisteredException(
                f"Service {service_type.__name__} is not registered"
            )

        descriptor = self._services[service_type]

        # Handle different lifetimes
        if descriptor.lifetime == ServiceLifetime.SINGLETON:
            return self._resolve_singleton(descriptor)
        elif descriptor.lifetime == ServiceLifetime.SCOPED:
            return self._resolve_scoped(descriptor)
        else:  # TRANSIENT
            return self._resolve_transient(descriptor)

    def _resolve_singleton(self, descriptor: ServiceDescriptor) -> Any:
        """Resolve singleton service."""
        if descriptor.service_type in self._singletons:
            return self._singletons[descriptor.service_type]

        # Create singleton instance
        instance = self._create_instance(descriptor)
        self._singletons[descriptor.service_type] = instance
        return instance

    def _resolve_scoped(self, descriptor: ServiceDescriptor) -> Any:
        """Resolve scoped service."""
        if descriptor.service_type in self._scoped_instances:
            return self._scoped_instances[descriptor.service_type]

        # Create scoped instance
        instance = self._create_instance(descriptor)
        self._scoped_instances[descriptor.service_type] = instance
        return instance

    def _resolve_transient(self, descriptor: ServiceDescriptor) -> Any:
        """Resolve transient service."""
        return self._create_instance(descriptor)

    def _create_instance(self, descriptor: ServiceDescriptor) -> Any:
        """Create service instance with dependency injection."""
        try:
            # Add to resolution stack for circular dependency detection
            self._resolution_stack.append(descriptor.service_type)

            # Use existing instance if available
            if descriptor.instance is not None:
                return descriptor.instance

            # Use factory if available
            if descriptor.factory is not None:
                return descriptor.factory()

            # Create instance using constructor injection
            implementation_type = descriptor.implementation_type

            # Get constructor parameters
            constructor = implementation_type.__init__
            signature = inspect.signature(constructor)
            type_hints = get_type_hints(constructor)

            # Resolve dependencies
            dependencies = {}
            for param_name, param in signature.parameters.items():
                if param_name == "self":
                    continue

                # Get parameter type
                param_type = type_hints.get(param_name)
                if param_type is None:
                    if param.annotation != inspect.Parameter.empty:
                        param_type = param.annotation
                    else:
                        raise ServiceResolutionException(
                            f"Cannot resolve parameter {param_name} for {implementation_type.__name__}: "
                            "no type annotation found"
                        )

                # Handle optional parameters
                if param.default != inspect.Parameter.empty:
                    if param_type in self._services:
                        dependencies[param_name] = self._resolve_internal(param_type)
                    else:
                        dependencies[param_name] = param.default
                else:
                    dependencies[param_name] = self._resolve_internal(param_type)

            # Create instance
            instance = implementation_type(**dependencies)

            self.logger.debug(
                f"Created instance of {implementation_type.__name__} with "
                f"dependencies: {list(dependencies.keys())}"
            )

            return instance

        except Exception as e:
            raise ServiceResolutionException(
                f"Failed to resolve {descriptor.service_type.__name__}: {e}"
            ) from e
        finally:
            # Remove from resolution stack
            if descriptor.service_type in self._resolution_stack:
                self._resolution_stack.remove(descriptor.service_type)

    def clear_scoped(self) -> None:
        """Clear scoped service instances."""
        with self._lock:
            self._scoped_instances.clear()
            self.logger.debug("Cleared scoped service instances")

    def is_registered(self, service_type: Type) -> bool:
        """
        Check if service type is registered.

        Args:
            service_type: Service type to check

        Returns:
            bool: True if registered, False otherwise
        """
        return service_type in self._services

    def get_registered_services(self) -> Dict[Type, ServiceDescriptor]:
        """
        Get all registered services.

        Returns:
            Dict[Type, ServiceDescriptor]: Registered services
        """
        return self._services.copy()


class DIScope:
    """
    Dependency injection scope manager.

    Implements context manager for scoped service lifetimes.
    """

    def __init__(self, container: ServiceContainer):
        """
        Initialize DI scope.

        Args:
            container: Service container
        """
        self.container = container

    def __enter__(self) -> ServiceContainer:
        """Enter scope."""
        return self.container

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Exit scope and clear scoped instances."""
        self.container.clear_scoped()


# Global container instance (Singleton pattern)
_global_container: Optional[ServiceContainer] = None
_container_lock = RLock()


def get_container(logger: Optional[logging.Logger] = None) -> ServiceContainer:
    """
    Get global service container instance.

    Args:
        logger: Optional logger instance

    Returns:
        ServiceContainer: Global container instance
    """
    global _global_container

    with _container_lock:
        if _global_container is None:
            _global_container = ServiceContainer(logger)
        return _global_container


def configure_services(
    configuration_func: Callable[[ServiceContainer], None],
    logger: Optional[logging.Logger] = None,
) -> ServiceContainer:
    """
    Configure services using configuration function.

    Args:
        configuration_func: Function to configure services
        logger: Optional logger instance

    Returns:
        ServiceContainer: Configured container
    """
    container = get_container(logger)
    configuration_func(container)
    return container


def resolve(service_type: Type[T]) -> T:
    """
    Resolve service from global container.

    Args:
        service_type: Service type to resolve

    Returns:
        T: Service instance
    """
    container = get_container()
    return container.resolve(service_type)


def register(
    service_type: Type[T],
    implementation_type: Type[T],
    lifetime: ServiceLifetime = ServiceLifetime.TRANSIENT,
) -> None:
    """
    Register service in global container.

    Args:
        service_type: Service interface or base type
        implementation_type: Concrete implementation type
        lifetime: Service lifetime
    """
    container = get_container()
    container.register(service_type, implementation_type, lifetime)


def register_factory(
    service_type: Type[T],
    factory: Callable[[], T],
    lifetime: ServiceLifetime = ServiceLifetime.TRANSIENT,
) -> None:
    """
    Register service factory in global container.

    Args:
        service_type: Service type
        factory: Factory function
        lifetime: Service lifetime
    """
    container = get_container()
    container.register_factory(service_type, factory, lifetime)


def register_instance(service_type: Type[T], instance: T) -> None:
    """
    Register service instance in global container.

    Args:
        service_type: Service type
        instance: Service instance
    """
    container = get_container()
    container.register_instance(service_type, instance)
