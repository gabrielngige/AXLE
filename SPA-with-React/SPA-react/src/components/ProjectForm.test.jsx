import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import ProjectForm from './ProjectForm';

describe('ProjectForm', () => {
  test('submitting form calls onAddProject with valid fields', () => {
    const handleAddMock = vi.fn();
    render(<ProjectForm onAddProject={handleAddMock} />);

    fireEvent.change(screen.getByLabelText(/Project Title/i), {
      target: { value: 'New Test Platform' },
    });
    fireEvent.change(screen.getByLabelText(/Description/i), {
      target: { value: 'Test description content.' },
    });
    fireEvent.click(screen.getByText(/Publish Project/i));

    expect(handleAddMock).toHaveBeenCalledTimes(1);
    expect(handleAddMock).toHaveBeenCalledWith(
      expect.objectContaining({
        title: 'New Test Platform',
        description: 'Test description content.',
      })
    );
  });

  test('does not submit when required fields are empty', () => {
    const handleAddMock = vi.fn();
    render(<ProjectForm onAddProject={handleAddMock} />);

    fireEvent.click(screen.getByText(/Publish Project/i));

    expect(handleAddMock).not.toHaveBeenCalled();
  });

  test('resets the form after successful submission', () => {
    const handleAddMock = vi.fn();
    render(<ProjectForm onAddProject={handleAddMock} />);

    const titleInput = screen.getByLabelText(/Project Title/i);
    const descInput = screen.getByLabelText(/Description/i);

    fireEvent.change(titleInput, { target: { value: 'My Project' } });
    fireEvent.change(descInput, { target: { value: 'Some description.' } });
    fireEvent.click(screen.getByText(/Publish Project/i));

    expect(titleInput.value).toBe('');
    expect(descInput.value).toBe('');
  });
});
